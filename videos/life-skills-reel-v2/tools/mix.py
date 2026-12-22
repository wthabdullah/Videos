"""Mixes the reel's soundtrack: voiceover, music bed and sound effects -> assets/audio/mix.wav.
Run:  python3 tools/mix.py
Deterministic. Times are reel seconds (voiceover file time minus 0.80 s; vo.wav is already cut).
Targets: music about 17 dB under the voice, master -14 LUFS integrated, true peak <= -1 dBTP."""
import os, re, subprocess, numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = f"{ROOT}/assets/audio"
SR, DUR = 48000, 34.8
N = int(SR * DUR)
TMP = os.environ.get("TMPDIR", "/tmp")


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
    p = f"{TMP}/_lufs.wav"; write(p, x)
    out = subprocess.run(["ffmpeg", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", out)[-1])


def db(g): return 10 ** (g / 20)


def place(bus, clip, t):
    i = int(round(t * SR)); j = min(N, i + len(clip))
    if i < 0: clip, i = clip[-i:], 0
    if j > i: bus[i:j] += clip[: j - i]


def fade(clip, fin=0.004, fout=0.05):
    n = len(clip); a, b = int(fin * SR), min(int(fout * SR), n)
    if a: clip[:a] *= np.linspace(0, 1, a)[:, None]
    if b: clip[n - b:] *= np.linspace(1, 0, b)[:, None]
    return clip


rng = np.random.default_rng(7)   # seeded: same paper every run


def flick(length=0.06, lo=1800, hi=7000, decay=0.018):
    """One page flicking past: band-limited noise with a fast attack and a short tail."""
    n = int(length * SR)
    x = rng.standard_normal(n)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    X *= ((f > lo) & (f < hi)) * (1 + 0.6 * np.cos(f / 900))
    x = np.fft.irfft(X, n)
    t = np.arange(n) / SR
    env = (1 - np.exp(-t / 0.002)) * np.exp(-t / decay)
    x = x * env; x /= np.abs(x).max() + 1e-9
    pan = rng.uniform(-0.25, 0.25)
    return np.stack([x * (1 - pan), x * (1 + pan)], 1).astype(np.float32)


def turn(length=0.42):
    """The last, slow page turn: a soft paper swish that rises and falls."""
    n = int(length * SR)
    x = rng.standard_normal(n)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    X *= ((f > 700) & (f < 6000))
    x = np.fft.irfft(X, n)
    t = np.linspace(0, 1, n)
    x *= np.sin(np.pi * t) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t) ** 2)
    x /= np.abs(x).max() + 1e-9
    return np.stack([x, x], 1).astype(np.float32)


def tear(length=0.16):
    """Paper giving way: crackle of short clicks over noise."""
    n = int(length * SR)
    x = rng.standard_normal(n) * 0.35
    for c in rng.integers(0, n - 200, 38): x[c:c + 60] += rng.standard_normal(60) * 1.6
    X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR); X *= (f > 1200); x = np.fft.irfft(X, n)
    x *= np.exp(-np.linspace(0, 1, n) * 2.2)
    x /= np.abs(x).max() + 1e-9
    return np.stack([x, x], 1).astype(np.float32)


def swoosh(length=0.55, peak=0.6, lo=120, hi=1400):
    """A soft air movement, no hiss: low-band noise under a smooth rise-and-fall, brightening slightly to the peak."""
    n = int(length * SR)
    x = rng.standard_normal(n)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    X *= ((f > lo) & (f < hi)) * np.exp(-f / 900)
    x = np.fft.irfft(X, n)
    u = np.linspace(0, 1, n)
    env = np.where(u < peak, (u / peak) ** 2, ((1 - u) / (1 - peak)) ** 1.5)
    x *= env; x /= np.abs(x).max() + 1e-9
    k = int(0.004 * SR); y = x.copy()                    # a touch of width: right channel 4 ms late
    y[k:] = x[:-k]; y[:k] = 0
    return np.stack([x, y], 1).astype(np.float32)


# ---------------------------------------------------------------- voice
vo = load(f"{A}/vo.wav")[:N]
# 0.9 s of breath after "course ka", so FREE CERTIFICATE has its own beat (27.40 is silence in the recording)
c = int(27.40 * SR); vo = np.concatenate([vo[:c], np.zeros((int(0.9 * SR), 2), np.float32), vo[c:]])[:N]
voice = np.zeros((N, 2), np.float32); voice[: len(vo)] = vo

# ---------------------------------------------------------------- music: Julius Nox, Sounds of the Middle East (CC BY 3.0)
MUSIC_IN = 126.435          # the downbeat the GBC reel used for ONE now lands on نہیں (3.72)
mus = load(f"{A}/music/sounds-of-the-middle-east.mp3", MUSIC_IN, DUR)
music = np.zeros((N, 2), np.float32); music[: len(mus)] = mus[:N]
t = np.arange(N) / SR
def ramp(t, a, b, g0, g1): return np.clip((t - a) / (b - a), 0, 1) * (g1 - g0) + g0
auto = np.zeros(N)
auto += ramp(t, 0.0, 0.20, -40, 0)                        # in
auto += ramp(t, 2.30, 2.40, 0, -8) - ramp(t, 3.62, 3.72, 0, -8)   # hold the breath on "lekin ... sab", back for نہیں
auto += ramp(t, 27.20, 27.34, 0, 4) - ramp(t, 28.40, 28.60, 0, 4)
auto += ramp(t, 32.80, 33.20, 0, 5)                       # voice ends, music up for the end card
auto += ramp(t, 34.50, 34.80, 0, -12)                     # out
k = int(SR * 2 / 30); auto = np.convolve(auto, np.ones(k) / k, mode="same")
music *= db(auto)[:, None].astype(np.float32)

# ---------------------------------------------------------------- effects
SFX = f"{A}/sfx"
fx = np.zeros((N, 2), np.float32)
# the riffle: one flick as each leaf passes upright (start + half its duration, see FLIPS in index.html)
FLIPS = [[-0.08, 0.30], [0.16, 0.32], [0.42, 0.30], [0.64, 0.28], [0.84, 0.26], [1.00, 0.24], [1.14, 0.22], [1.26, 0.21],
         [1.37, 0.20], [1.47, 0.20], [1.56, 0.20], [1.65, 0.21], [1.75, 0.22], [1.87, 0.24], [2.02, 0.27]]
for i, (s, d) in enumerate(FLIPS):
    g = -19 + 3 * np.sin(i * 1.7) + (2 if 8 <= i <= 12 else 0)
    place(fx, flick() * db(g), s + d / 2 - 0.01)
place(fx, turn() * db(-21), 2.44)                         # the last slow turn
place(fx, tear() * db(-20), 2.99)                         # the bubble gives way
place(fx, swoosh(0.62, 0.70) * db(-24), 3.98)             # through the hole: peaks as the hole fills the frame (4.42)
place(fx, swoosh(0.55, 0.55) * db(-27), 23.84)
place(fx, swoosh(0.60, 0.70) * db(-26), 10.86)           # into the tangle            # Pull to plum: peaks as the sheet crosses the middle

EVENTS = [  # (file, src start, length, reel t, gain dB)
    ('thud_405705', 0, 0.6, 0, -17),
    ('pop_691907', 0.03, 0.4, 3, -17),
    ('thud_405705', 0, 0.6, 3.72, -11),
    ('pop_691907', 0.03, 0.4, 6.62, -21),
    ('thud_405705', 0, 0.6, 7.24, -21),
    ('slide_470189', 0, 0.4, 7.72, -23),
    ('pop_691907', 0.03, 0.4, 8.92, -19),
    ('scribble_761665', 0.02, 0.43, 9.42, -19),
    ('scribble_761665', 0.02, 0.43, 9.86, -21),
    ('thud_405705', 0, 0.6, 12.82, -18),
    ('thud_405705', 0, 0.6, 13.22, -15),
    ('stamp_683031', 0.12, 0.5, 14.72, -17),
    ('slide_470189', 0, 0.4, 15.14, -20),
    ('stamp_683031', 0.12, 0.5, 16.12, -17),
    ('stamp_683031', 0.12, 0.5, 16.98, -17),
    ('slide_470189', 0, 0.4, 17.38, -21),
    ('stamp_683031', 0.12, 0.5, 18.02, -18),
    ('thud_879272', 0, 0.53, 18.28, -15),
    ('pop_691907', 0.03, 0.4, 19.0, -18),
    ('stamp_683031', 0.12, 0.5, 19.52, -17),
    ('slide_470189', 0, 0.4, 21.78, -17),
    ('stamp_683031', 0.12, 0.5, 23.32, -11),
    ('thud_879272', 0, 0.53, 23.32, -15),
    ('slide_470189', 0, 0.4, 24.86, -19),
    ('thud_879272', 0, 0.53, 25.52, -13),
    ('thud_405705', 0, 0.6, 25.98, -19),
    ('thud_405705', 0, 0.6, 26.56, -17),
    ('stamp_683031', 0.12, 0.5, 27.34, -9),
    ('thud_879272', 0, 0.53, 27.34, -12),
    ('thud_405705', 0, 0.6, 28.54, -12),
    ('slide_470189', 0, 0.4, 29.1, -18),
    ('pop_691907', 0.03, 0.4, 29.52, -22),
    ('slide_470189', 0, 0.4, 29.78, -18),
    ('pop_691907', 0.03, 0.4, 30.12, -22),
    ('thud_405705', 0, 0.6, 30.64, -18),
    ('stamp_683031', 0.12, 0.5, 31.02, -13),
    ('pop_691907', 0.03, 0.4, 31.5, -16),
    ('slide_470189', 0, 0.4, 32.1, -19),
]
cache = {}
for name, s0, ln, rt, g in EVENTS:
    key = (name, s0, ln)
    if key not in cache:
        c = load(f"{SFX}/{name}.mp3", s0, ln)
        cache[key] = fade(c / (np.abs(c).max() + 1e-9))
    place(fx, cache[key] * db(g), rt)

# ---------------------------------------------------------------- balance and master
vi, _ = lufs(voice)
mi, _ = lufs(music * db(np.where(auto > -3, 0, -60))[:, None])
music *= db((vi - 17.0) - mi)
mix = voice + music + fx
i, _ = lufs(mix)
mix *= db(-12.6 - i)
write(f"{TMP}/_pre.wav", mix)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{TMP}/_pre.wav", "-af",
                      "aresample=192000,alimiter=limit=0.68:attack=2:release=40:level=false:latency=true,aresample=48000",
                      "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout
mix = np.frombuffer(raw, np.float32).reshape(-1, 2)[:N].copy()
write(f"{A}/mix.wav", mix)
fi, ftp = lufs(mix)
print(f"mix.wav: voice {vi:.1f} LUFS, bed {vi - 17:.1f} LUFS; master {fi:.1f} LUFS, true peak {ftp:.1f} dBTP; {len(EVENTS) + len(FLIPS) + 2} sfx")
