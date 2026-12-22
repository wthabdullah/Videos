"""Mixes the reel's soundtrack: voiceover, music bed and sound effects -> assets/audio/mix.wav.
Run:  python3 tools/mix.py
Deterministic. Times are reel seconds (voiceover file time minus 0.35 s).
Targets: music about 17 dB under the voice, master -14 LUFS integrated, true peak <= -1 dBTP."""
import os, re, sys, subprocess, numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = f"{ROOT}/assets/audio"
SR, DUR = 48000, 36.0
OUTNAME = "mix.wav"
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
auto += ramp(t, 35.20, 35.40, 0, 4)                                 # voice ends, music up for the end card
auto += ramp(t, 35.55, 36.0, 0, -40)                                # loop tail
# smooth the dip edges (2 frames)
k = int(SR * 2 / 30); kern = np.ones(k) / k
auto = np.convolve(auto, kern, mode="same")
music *= db(auto)[:, None].astype(np.float32)

# ---------------------------------------------------------------- effects (CC0, Freesound): (file, src start, length, reel t, gain dB)
SFX = f"{A}/sfx"
_a, _b = (2.62, 0.36), (0.34, 0.34)    # two passes in "Wrapping cloth"
EVENTS = [   # quieter than v1 under speech; louder only where a word lands with a picture
    ("scribble_761665", 0.03, 0.26, 0.10, -17), ("scribble_761665", 0.03, 0.26, 0.30, -19),   # first answer
    ("scribble_761665", 0.03, 0.26, 1.76, -18),   # second answer
    ("marker_850820", 0.08, 0.30, 3.12, -15), ("stamp_683031", 0.12, 0.50, 3.46, -11), ("thud_405705", 0.00, 0.60, 3.46, -13),   # struck out, BOTH
    ("slide_470189", 0.00, 0.35, 4.12, -19), ("pop_691907", 0.03, 0.40, 6.32, -18),           # cut to her; the thought
    ("stamp_683031", 0.12, 0.50, 7.93, -12), ("stamp_683031", 0.12, 0.50, 8.91, -12), ("stamp_683031", 0.12, 0.50, 10.67, -11), ("thud_405705", 0.00, 0.60, 10.67, -16),
    ("whoosh_242721", 3.00, 1.30, 11.05, -18),    # the street comes in
    *[("cloth_718668", 0.34, 0.20, t - 0.03, -21) for t in (12.05, 12.45, 12.85, 13.25, 14.10)],  # plastic lands
    ("thud_405705", 0.00, 0.60, 13.69, -16), ("pop_691907", 0.03, 0.40, 14.56, -17),          # PROBLEM; the pin
    ("sewing_699198", 0.04, 0.48, 15.78, -18), ("pop_691907", 0.03, 0.40, 16.45, -18),        # stitched; handles on
    ("cloth_718668", 2.62, 0.36, 17.35, -19), *[("pop_691907", 0.03, 0.30, 17.6 + i * 0.1, -23) for i in range(1, 5)],  # out to the stall; stock goes up
    ("coin_823147", 0.00, 0.67, 19.74, -17), ("coin_823147", 0.00, 0.67, 21.62, -17),         # two sales
    ("coin_823147", 0.00, 0.67, 22.11, -18), ("pen_337087", 0.00, 0.32, 22.30, -21), ("pen_337087", 0.00, 0.32, 22.62, -21), ("scribble_761665", 0.05, 0.10, 23.12, -20),  # the khata
    ("cloth_718668", 2.62, 0.36, 24.68, -20), ("cloth_718668", 2.62, 0.36, 25.88, -20),       # along the road
    ("pop_691907", 0.03, 0.40, 23.98, -17), ("pop_691907", 0.03, 0.40, 25.20, -17), ("pop_691907", 0.03, 0.40, 26.38, -15),
    ("whoosh_242721", 3.00, 1.30, 26.90, -17),
    ("slide_470189", 0.00, 0.35, 28.70, -16), ("slide_470189", 0.00, 0.35, 29.65, -16), ("pop_691907", 0.03, 0.40, 30.15, -17),
    ("thud_879272", 0.00, 0.53, 31.46, -9), ("stamp_683031", 0.12, 0.50, 31.46, -14),         # FREE
    ("thud_405705", 0.00, 0.60, 32.50, -13), ("pop_691907", 0.03, 0.40, 33.47, -18), ("pop_691907", 0.03, 0.40, 33.99, -15),
]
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
print(f"{OUTNAME}: voice {vi:.1f} LUFS, music bed set to {vi - 17:.1f} LUFS; master {fi:.1f} LUFS, true peak {ftp:.1f} dBTP; {len(EVENTS)} sfx events")
