"""Mixes the reel's soundtrack: voiceover, music bed and sound effects -> assets/audio/mix.wav.
Deterministic. Times are reel seconds (voiceover file time minus 0.35 s).
Targets: music about 17 dB under the voice, master -14 LUFS integrated, true peak <= -1 dBTP."""
import os, re, sys, subprocess, numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = f"{ROOT}/assets/audio"
SR, DUR = 48000, 37.0
HOOK = "B" if "--hook" in sys.argv and sys.argv[sys.argv.index("--hook") + 1] == "B" else "A"
OUTNAME = "mix.wav" if HOOK == "A" else "mix-hookB.wav"
N = int(SR * DUR)


def load(path, start=0.0, length=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start}", "-i", path]
    if length: cmd += ["-t", f"{length}"]
    cmd += ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    a = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
    return a.reshape(-1, 2).copy()


def lufs(x):
    p = "/tmp/_lufs.wav"; write(p, x)
    out = subprocess.run(["ffmpeg", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1]); tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", out)[-1])
    return i, tp


def write(p, x):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", p],
                   input=x.astype(np.float32).tobytes(), check=True)


def db(g): return 10 ** (g / 20)


def place(bus, clip, t):
    i = int(round(t * SR)); j = min(N, i + len(clip))
    if j > i: bus[i:j] += clip[: j - i]


def fade(clip, fin=0.004, fout=0.05):
    n = len(clip); a, b = int(fin * SR), int(fout * SR)
    if a: clip[:a] *= np.linspace(0, 1, a)[:, None]
    if b: clip[n - b:] *= np.linspace(1, 0, b)[:, None]
    return clip


# ---------------------------------------------------------------- voice
vo = load(f"{A}/vo.wav", 0.35)[:N]
voice = np.zeros((N, 2), np.float32); voice[: len(vo)] = vo

# ---------------------------------------------------------------- music: Julius Nox, Sounds of the Middle East (CC BY 3.0)
MUSIC_IN = 126.955          # a downbeat lands on reel 3.20 (ONE); the track's own ending lands on the end card
mus = load(f"{A}/music/sounds-of-the-middle-east.mp3", MUSIC_IN, DUR)
music = np.zeros((N, 2), np.float32); music[: len(mus)] = mus[:N]
t = np.arange(N) / SR
def ramp(t, a, b, g0, g1):  # linear dB ramp from g0 at a to g1 at b
    return np.clip((t - a) / (b - a), 0, 1) * (g1 - g0) + g0
auto = np.zeros(N)
auto += ramp(t, 0.0, 0.25, -40, 0)                                  # fade in
auto += np.where((t > 1.62) & (t < 2.10), -10, 0)                   # a breath at "Kis"
auto += ramp(t, 27.10, 27.30, 0, -30) - ramp(t, 28.55, 28.80, 0, -30)  # near silence: "And the best part?"
auto += ramp(t, 35.25, 35.70, 0, 5)                                 # voice ends, music up for the end card
auto += ramp(t, 36.55, 37.0, 0, -40)                                # loop tail
# smooth the dip edges (2 frames)
k = int(SR * 2 / 30); kern = np.ones(k) / k
auto = np.convolve(auto, kern, mode="same")
music *= db(auto)[:, None].astype(np.float32)

# ---------------------------------------------------------------- effects (CC0, Freesound): (file, src start, length, reel t, gain dB)
SFX = f"{A}/sfx"
EVENTS = [
    ("rustle_52291", 0.40, 0.90, 0.06, -26),      # newspaper settles
    ("paperbag_264167", 0.03, 0.50, 1.71, -17),   # fold one
    ("paperbag_51159", 0.00, 0.35, 2.31, -17),    # fold two
    ("coin_510735", 0.25, 1.50, 3.10, -15),       # coins into the lifafa
    ("thud_405705", 0.00, 0.60, 3.20, -12),       # ONE
    ("slide_470189", 0.00, 0.35, 4.25, -19),      # the course card prints
    ("pop_691907", 0.03, 0.40, 6.53, -17),        # سوچ
    ("whoosh_242721", 3.00, 1.30, 6.95, -17),     # Pull to oat
    ("stamp_683031", 0.12, 0.50, 7.95, -13),      # مسئلہ
    ("stamp_683031", 0.12, 0.50, 8.91, -14),      # حل
    ("stamp_683031", 0.12, 0.50, 10.69, -12),      # بزنس
    ("slide_470189", 0.00, 0.35, 11.50, -14),     # the street prints
    ("thud_405705", 0.00, 0.60, 13.69, -17),      # PROBLEM
    ("pop_691907", 0.03, 0.40, 14.49, -18),       # the pin
    ("paperbag_446248", 0.06, 0.80, 16.01, -17),  # newspaper folds into a bag
    ("slide_470189", 0.00, 0.35, 17.99, -13),     # the bundle slides on
    ("coin_823147", 0.00, 0.67, 19.15, -15),      # coins on the counter
    ("slide_470189", 0.00, 0.35, 20.10, -17),     # the three panels print
    ("slide_470189", 0.00, 0.35, 20.95, -17),
    ("slide_470189", 0.00, 0.35, 21.79, -17),
    ("stamp_683031", 0.12, 0.45, 24.75, -19),     # step seals 1, 2, 3 on the beat
    ("stamp_683031", 0.12, 0.45, 25.17, -19),
    ("stamp_683031", 0.12, 0.45, 25.60, -18),
    ("whoosh_242721", 3.00, 1.30, 26.83, -17),    # Pull to plum
    ("slide_470189", 0.00, 0.35, 28.75, -16),     # Hub print
    ("thud_879272", 0.00, 0.53, 31.41, -9),       # FREE
    ("stamp_683031", 0.12, 0.50, 31.41, -15),
    ("thud_405705", 0.00, 0.60, 32.47, -14),      # SIGN UP
    ("slide_470189", 0.00, 0.35, 33.60, -16),     # logo card
]
if HOOK == "B":
    # Hook B has no newspaper and no coins: drop those, and give the two words their own soft pops.
    EVENTS = [e for e in EVENTS if not (e[3] < 3.15)] + [("pop_691907", 0.03, 0.40, 0.17, -21), ("pop_691907", 0.03, 0.40, 0.89, -21)]
fx = np.zeros((N, 2), np.float32)
cache = {}
for name, s0, ln, rt, g in EVENTS:
    key = (name, s0, ln)
    if key not in cache:
        c = load(f"{SFX}/{name}.mp3", s0, ln)
        c = fade(c / (np.abs(c).max() + 1e-9))
        cache[key] = c
    place(fx, cache[key] * db(g), rt)

# ---------------------------------------------------------------- balance and master
vi, _ = lufs(voice)
mi, _ = lufs(music * db(np.where(auto > -3, 0, -60))[:, None])     # bed level while it plays under the voice
music *= db((vi - 17.0) - mi)
mix = voice + music + fx
i, tp = lufs(mix)
mix *= db(-14.0 - i)
# safety limiter on the master (ffmpeg alimiter, delay compensated), ceiling -1.5 dBFS sample, oversampled check below
write("/tmp/_pre.wav", mix)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "/tmp/_pre.wav", "-af",
                      "aresample=192000,alimiter=limit=0.80:attack=2:release=40:level=false:latency=true,aresample=48000",
                      "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout
mix = np.frombuffer(raw, np.float32).reshape(-1, 2)[:N].copy()
write(f"{A}/{OUTNAME}", mix)
fi, ftp = lufs(mix)
print(f"hook {HOOK} -> {OUTNAME}: voice {vi:.1f} LUFS, music bed set to {vi - 17:.1f} LUFS; master {fi:.1f} LUFS, true peak {ftp:.1f} dBTP; {len(EVENTS)} sfx events")
