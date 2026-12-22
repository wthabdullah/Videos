"""Mixes a reel's soundtrack from its sound.json -> <project>/assets/audio/mix.wav.
Run:  python3 reel-kit/tools/mix.py videos/<slug>
Deterministic. Times are reel seconds. Targets: music bed about 17 dB under the voice, master -14 LUFS,
true peak under -2.5 dBTP (so the renderer has no reason to lower it).

sound.json:
{
  "duration": 35.5,
  "music": { "file": "sounds-of-the-middle-east.mp3", "in": 126.435, "under_voice_db": 17,
             "ramps": [[t0, t1, db_from, db_to], ...] },          # optional automation, added in dB
  "sfx":   [["thud", 3.72, -11], ["stamp", 14.76, -15], ...],     # named effects, see SFX below
  "synth": [["flick", 0.12, -19], ["turn", 2.44, -21], ["tear", 2.99, -20], ["swoosh", 3.98, -24, 0.62, 0.70]]
}
Named effects come from reel-kit/assets/sfx (CC0, Freesound; authors in reel-kit/CREDITS.md).
Synth effects are made here from seeded noise: no files, nothing to credit."""
import os, re, sys, json, subprocess, numpy as np

PROJ = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.getcwd()
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = f"{PROJ}/assets/audio"
SRC_SFX, SRC_MUSIC = f"{KIT}/assets/sfx", f"{KIT}/assets/music"
CFG = json.load(open(f"{PROJ}/sound.json"))
SR, DUR = 48000, float(CFG["duration"])
N = int(SR * DUR)
TMP = os.environ.get("TMPDIR", "/tmp")

# name: (file, source start s, length s)
SFX = {
    "thud":     ("thud_405705", 0.00, 0.60),   # heavy word landing
    "thud2":    ("thud_879272", 0.00, 0.53),   # rounder, for one big beat
    "stamp":    ("stamp_683031", 0.12, 0.50),  # stamps, tiles, seals
    "pop":      ("pop_691907", 0.03, 0.40),    # small things appearing
    "slide":    ("slide_470189", 0.00, 0.40),  # a print or card landing
    "scribble": ("scribble_761665", 0.02, 0.43),  # pen or pencil marks
    "marker":   ("marker_850820", 0.08, 0.30), # a strike-through
    "cloth":    ("cloth_718668", 0.34, 0.34),  # a soft swish
}


def load(path, start=0.0, length=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start}", "-i", path]
    if length: cmd += ["-t", f"{length}"]
    cmd += ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    a = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
    return a.reshape(-1, 2).copy()


def write(p, x):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", p],
                   input=x.astype(np.float32).tobytes(), check=True)


def lufs(x):
    if not np.any(x): return -70.0, -70.0
    p = f"{TMP}/_lufs.wav"; write(p, x)
    out = subprocess.run(["ffmpeg", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", out)[-1])


def db(g): return 10 ** (g / 20)


def place(bus, clip, t):
    i = int(round(t * SR))
    if i < 0: clip, i = clip[-i:], 0
    j = min(N, i + len(clip))
    if j > i: bus[i:j] += clip[: j - i]


def fade(clip, fin=0.004, fout=0.05):
    n = len(clip); a, b = int(fin * SR), min(int(fout * SR), n)
    if a: clip[:a] *= np.linspace(0, 1, a)[:, None]
    if b: clip[n - b:] *= np.linspace(1, 0, b)[:, None]
    return clip


rng = np.random.default_rng(7)


def band(n, lo, hi, tilt=None):
    x = rng.standard_normal(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    X *= (f > lo) & (f < hi)
    if tilt: X *= np.exp(-f / tilt)
    return np.fft.irfft(X, n)


def st(x, pan=0.0, delay=0.0):
    x = x / (np.abs(x).max() + 1e-9); y = x.copy()
    k = int(delay * SR)
    if k: y[k:] = x[:-k]; y[:k] = 0
    return np.stack([x * (1 - pan), y * (1 + pan)], 1).astype(np.float32)


def flick(length=0.06):            # one page flicking past
    n = int(length * SR); t = np.arange(n) / SR
    return st(band(n, 1800, 7000) * (1 - np.exp(-t / 0.002)) * np.exp(-t / 0.018), rng.uniform(-0.25, 0.25))


def turn(length=0.42):             # a slow page turn
    n = int(length * SR); u = np.linspace(0, 1, n)
    return st(band(n, 700, 6000) * np.sin(np.pi * u) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * u) ** 2))


def tear(length=0.16):             # paper giving way
    n = int(length * SR); x = rng.standard_normal(n) * 0.35
    for c in rng.integers(0, n - 200, 38): x[c:c + 60] += rng.standard_normal(60) * 1.6
    X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR); X *= f > 1200
    return st(np.fft.irfft(X, n) * np.exp(-np.linspace(0, 1, n) * 2.2))


def swoosh(length=0.55, peak=0.6):  # soft air, no hiss: for camera moves and page transitions
    n = int(length * SR); u = np.linspace(0, 1, n)
    env = np.where(u < peak, (u / peak) ** 2, ((1 - u) / (1 - peak)) ** 1.5)
    return st(band(n, 120, 1400, tilt=900) * env, delay=0.004)


def chalk(length=0.5):             # chalk on a board: gritty, rhythmic
    n = int(length * SR); u = np.linspace(0, 1, n)
    grit = band(n, 2500, 9000) * (0.4 + 0.6 * (np.sin(2 * np.pi * 14 * u) > 0.2))
    return st(grit * np.sin(np.pi * u) ** 0.5)


def thump(length=0.25):            # a soft low hit for drops and slams, no file needed
    n = int(length * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * (70 + 60 * np.exp(-t / 0.03)) * t) * np.exp(-t / 0.07) + 0.15 * band(n, 200, 2000) * np.exp(-t / 0.02)
    return st(x)


SYNTH = {"flick": flick, "turn": turn, "tear": tear, "swoosh": swoosh, "chalk": chalk, "thump": thump}

# ---------------------------------------------------------------- voice
voice = np.zeros((N, 2), np.float32)
if os.path.exists(f"{A}/vo.wav"):
    vo = load(f"{A}/vo.wav")[:N]; voice[: len(vo)] = vo

# ---------------------------------------------------------------- music
music = np.zeros((N, 2), np.float32)
mc = CFG.get("music")
t = np.arange(N) / SR
auto = np.zeros(N)
if mc:
    mus = load(f"{SRC_MUSIC}/{mc['file']}", mc.get("in", 0), DUR); music[: len(mus)] = mus[:N]
    def ramp(a, b, g0, g1): return np.clip((t - a) / max(1e-3, b - a), 0, 1) * (g1 - g0) + g0
    auto += ramp(0.0, 0.20, -40, 0) + ramp(DUR - 0.5, DUR, 0, -40)
    for a, b, g0, g1 in mc.get("ramps", []): auto += ramp(a, b, g0, g1)
    k = int(SR * 2 / 30); auto = np.convolve(auto, np.ones(k) / k, mode="same")
    music *= db(auto)[:, None].astype(np.float32)

# ---------------------------------------------------------------- effects
fx = np.zeros((N, 2), np.float32)
cache = {}
for name, rt, g in CFG.get("sfx", []):
    f, s0, ln = SFX[name]
    if name not in cache:
        c = load(f"{SRC_SFX}/{f}.mp3", s0, ln); cache[name] = fade(c / (np.abs(c).max() + 1e-9))
    place(fx, cache[name] * db(g), rt)
for ev in CFG.get("synth", []):
    name, rt, g, *args = ev
    place(fx, SYNTH[name](*args) * db(g), rt)

# ---------------------------------------------------------------- balance and master
vi, _ = lufs(voice)
if mc:
    mi, _ = lufs(music * db(np.where(auto > -3, 0, -60))[:, None])
    target = (vi if vi > -60 else -30) - mc.get("under_voice_db", 17)
    music *= db(target - mi)
mix = voice + music + fx
i, _ = lufs(mix)
if i > -60: mix *= db(-12.6 - i)
write(f"{TMP}/_pre.wav", mix)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{TMP}/_pre.wav", "-af",
                      "aresample=192000,alimiter=limit=0.68:attack=2:release=40:level=false:latency=true,aresample=48000",
                      "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout
mix = np.frombuffer(raw, np.float32).reshape(-1, 2)[:N].copy()
if len(mix) < N: mix = np.vstack([mix, np.zeros((N - len(mix), 2), np.float32)])
os.makedirs(A, exist_ok=True)
write(f"{A}/mix.wav", mix)
fi, ftp = lufs(mix)
print(f"mix.wav: voice {vi:.1f} LUFS; master {fi:.1f} LUFS, true peak {ftp:.1f} dBTP; "
      f"{len(CFG.get('sfx', []))} sfx, {len(CFG.get('synth', []))} synth")
