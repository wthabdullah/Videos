"""Score for the DYH course launch video, synthesised from scratch (numpy only).

Everything is placed on the same grid as index.html:
  H = 1.1 s (the flare / curtain hit), beat B = 0.425 s (about 141 bpm).
Run:  python3 audio/make_music.py  ->  audio/music.wav
"""
import numpy as np
import wave
import os

SR = 48000
DUR = 50.0
N = int(SR * DUR)
H, B = 2.0, 0.425


def at(beats):
    return H + beats * B


rng = np.random.default_rng(20261208)
L = np.zeros(N)
R = np.zeros(N)
FX_L = np.zeros(N)  # reverb send
FX_R = np.zeros(N)


def add(sig, t, gain=1.0, pan=0.0, send=0.25):
    i = int(t * SR)
    if i >= N:
        return
    sig = sig[: N - i]
    gl = np.cos((pan + 1) * np.pi / 4) * gain
    gr = np.sin((pan + 1) * np.pi / 4) * gain
    L[i:i + len(sig)] += sig * gl
    R[i:i + len(sig)] += sig * gr
    FX_L[i:i + len(sig)] += sig * gl * send
    FX_R[i:i + len(sig)] += sig * gr * send


def tvec(d):
    return np.arange(int(d * SR)) / SR


def hz(note):  # MIDI -> Hz
    return 440.0 * 2 ** ((note - 69) / 12)


def stft_filter(x, gain_fn):
    """Time-varying spectral filter. gain_fn(freqs, t_seconds) -> gains."""
    n, hop = 2048, 512
    win = np.hanning(n)
    pad = np.concatenate([np.zeros(n), x, np.zeros(n)])
    out = np.zeros_like(pad)
    norm = np.zeros_like(pad)
    freqs = np.fft.rfftfreq(n, 1 / SR)
    for s in range(0, len(pad) - n, hop):
        seg = pad[s:s + n] * win
        spec = np.fft.rfft(seg) * gain_fn(freqs, (s - n + n / 2) / SR)
        out[s:s + n] += np.fft.irfft(spec) * win
        norm[s:s + n] += win ** 2
    out /= np.maximum(norm, 1e-6)
    return out[n:n + len(x)]


def bandpass(f0, q=2.0):
    def g(freqs, t):
        c = f0(t) if callable(f0) else f0
        return np.exp(-0.5 * (np.log2(np.maximum(freqs, 1) / c) * q) ** 2)
    return g


def lowpass(fc):
    def g(freqs, t):
        c = fc(t) if callable(fc) else fc
        return 1 / np.sqrt(1 + (freqs / c) ** 4)
    return g


def highpass(fc):
    def g(freqs, t):
        return 1 / np.sqrt(1 + (fc / np.maximum(freqs, 1)) ** 4)
    return g


def env(t, a, d):
    e = np.exp(-t / d)
    if a > 0:
        e *= np.minimum(t / a, 1)
    return e


# ---------------- instruments ----------------

def kick(g=1.0):
    t = tvec(0.6)
    f = 45 + 95 * np.exp(-t / 0.045)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env(t, 0.002, 0.22) * g


def boom():
    t = tvec(3.0)
    f = 38 + 110 * np.exp(-t / 0.12)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * env(t, 0.003, 0.9)
    n = rng.standard_normal(len(t)) * env(t, 0.001, 0.25)
    n = stft_filter(n, lowpass(2500))
    return body * 0.9 + n * 0.5


def hat(g=1.0):
    t = tvec(0.12)
    n = rng.standard_normal(len(t)) * env(t, 0.001, 0.025)
    return stft_filter(n, highpass(7000)) * g


def snare(g=1.0):
    t = tvec(0.35)
    n = stft_filter(rng.standard_normal(len(t)), bandpass(2500, 1.2)) * env(t, 0.001, 0.09)
    tone = np.sin(2 * np.pi * 190 * t) * env(t, 0.001, 0.05)
    return (n * 1.4 + tone * 0.6) * g


def crash():
    t = tvec(4.0)
    n = rng.standard_normal(len(t)) * env(t, 0.002, 0.7)
    return stft_filter(n, highpass(5500)) * 0.4


def tom(note, g=1.0):
    t = tvec(0.7)
    f = hz(note) * (1 + 0.6 * np.exp(-t / 0.03))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env(t, 0.002, 0.18) * g


def bell(note, d=1.4, g=1.0):
    t = tvec(d * 2.5)
    f = hz(note)
    idx = 2.2 * np.exp(-t / 0.25)
    s = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * 3.5 * t))
    s += 0.35 * np.sin(2 * np.pi * f * 2 * t) * env(t, 0, d * 0.4)
    return s * env(t, 0.003, d) * g


def pluck(note, g=1.0):
    t = tvec(0.9)
    f = hz(note)
    s = sum(np.sin(2 * np.pi * f * k * t) / k * np.exp(-t * k * 3.0) for k in range(1, 8))
    return s * env(t, 0.002, 0.35) * g


def pad_chord(notes, d, g=1.0, bright=1.0):
    t = tvec(d)
    s = np.zeros(len(t))
    for nt in notes:
        f = hz(nt)
        for det in (-0.07, 0.0, 0.06):
            ff = f * 2 ** (det / 12)
            ph = rng.random() * 2 * np.pi
            for k in range(1, 9):
                if ff * k > 6000:
                    break
                s += np.sin(2 * np.pi * ff * k * t + ph * k) / k ** (1.6 / bright)
    a = np.minimum(t / 0.35, 1) * np.minimum((d - t) / 0.4, 1)
    return s * np.clip(a, 0, 1) / (len(notes) * 3) * g


def bass(note, d, g=1.0):
    t = tvec(d)
    f = hz(note)
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * np.sin(2 * np.pi * 3 * f * t)
    return s * env(t, 0.004, d * 0.6) * np.clip((d - t) / 0.05, 0, 1) * g


def noise_sweep(d, f_from, f_to, q=1.5, shape=2.0):
    t = tvec(d)
    n = rng.standard_normal(len(t))
    f = lambda tt: f_from * (f_to / f_from) ** np.clip(tt / d, 0, 1)
    n = stft_filter(n, bandpass(f, q))
    return n


# ---------------- harmony (D major) ----------------
# D  A  Bm  G   (each lasts 8 beats = 2 bars)
CHORDS = [
    (50, [62, 66, 69, 74]),
    (45, [61, 64, 69, 73]),
    (47, [62, 66, 71, 74]),
    (43, [62, 67, 71, 74]),
]
# Melody notes for the 7 courses (one bell per course), climbing the scale
COURSE_BELLS = [74, 76, 78, 79, 81, 83, 86]

# ---------------- 0 to H: the spark rises ----------------
t = tvec(H)
riser = noise_sweep(H, 250, 5000, q=1.2) * (t / H) ** 1.8
add(riser, 0.0, 0.55, send=0.4)
sw = np.sin(2 * np.pi * np.cumsum(220 * (8 ** (t / H))) / SR) * (t / H) ** 3
add(sw, 0.0, 0.18, send=0.5)

# ---------------- H: flare + curtain ----------------
add(boom(), H, 1.0, send=0.3)
add(crash(), H, 0.6, send=0.25)
add(pad_chord([50, 57, 62, 66, 69, 74], 3.2, bright=1.4), H, 0.55, send=0.8)
wh = noise_sweep(1.4, 3500, 400, q=1.0)
add(wh * env(tvec(1.4), 0.25, 0.6), H + 0.12, 0.45, pan=-0.5, send=0.5)
add(noise_sweep(1.4, 3500, 400, q=1.0) * env(tvec(1.4), 0.25, 0.6), H + 0.12, 0.45, pan=0.5, send=0.5)

# ---------------- title words ----------------
add(tom(45, 1.0), at(3), 0.8, pan=-0.4)
add(tom(50, 1.0), at(5), 0.8, pan=0.4)
add(boom(), at(7), 0.75)                      # the 7 lands
add(bell(74, 1.6), at(7), 0.35, send=0.6)
add(bell(81, 1.6), at(7), 0.22, send=0.6)

# ---------------- bed: pad from the sub-line, drums from course 1 ----------------
start = at(8)
k = 0
bar_t = start
end_bed = at(100)
while bar_t < end_bed - 0.01:
    root, notes = CHORDS[k % 4]
    d = min(8 * B, end_bed - bar_t)
    add(pad_chord(notes, d + 0.3), bar_t, 0.6, send=0.5)
    k += 1
    bar_t += 8 * B

# soft pulse under the title so the room never drops to silence
ARP = [0, 2, 3, 1]
for b2 in range(int((at(24) - at(8)) / (B / 2))):
    tb = at(8) + b2 * B / 2
    notes = CHORDS[0][1] if tb < at(16) else CHORDS[1][1]
    add(pluck(notes[ARP[b2 % 4]], 0.8), tb, 0.10 + 0.08 * (tb - at(8)) / (at(24) - at(8)), pan=0.25 * (-1) ** b2, send=0.5)
for b in range(20, 24):
    add(kick(0.6), at(b), 0.35 + 0.08 * (b - 20))
add(pad_chord([50, 57, 62, 66, 69], at(8) - at(7) + 0.3), at(7), 0.45, send=0.5)

# drums + bass from the first course card to the end of the hold
for b in range(24, 100):
    tb = at(b)
    root = CHORDS[((b - 8) // 8) % 4][0]
    big = b >= 84
    if b % 2 == 0:
        add(kick(), tb, 0.85 if big else 0.7)
    if b % 4 == 3 and b >= 32:
        add(snare(), tb - 0 * B, 0.35 if not big else 0.45, send=0.35)
    add(hat(), tb + B / 2, 0.22, pan=0.3)
    if big:
        add(hat(), tb, 0.12, pan=-0.3)
    add(bass(root, B * 0.9), tb, 0.38 if not big else 0.45, send=0.05)
    if b >= 84:
        add(bass(root + 12, B * 0.4), tb + B / 2, 0.16, send=0.05)

# course cards: a whoosh into each, a bell on the beat
for i in range(7):
    tc = at(24 + i * 8)
    add(noise_sweep(0.45, 800, 6000, q=1.2) * env(tvec(0.45), 0.3, 0.12), tc - 0.4, 0.28, pan=0.6, send=0.3)
    add(bell(COURSE_BELLS[i], 1.5), tc, 0.34, pan=-0.15 + i * 0.05, send=0.6)
    add(pluck(COURSE_BELLS[i] - 12), tc + 2 * B, 0.18, send=0.4)
    add(pluck(COURSE_BELLS[i] - 5), tc + 3 * B, 0.14, send=0.4)

# ---------------- build into "all seven" ----------------
G = at(80)
t = tvec(at(84) - at(76))
build = noise_sweep(len(t) / SR, 400, 8000, q=1.0) * (t / t[-1]) ** 2
add(build, at(76), 0.35, send=0.5)
for r in range(16):  # snare roll, accelerating
    add(snare(0.5 + r / 32), at(76) + r * B / 2, 0.25 + r * 0.012, send=0.3)
for i in range(7):  # columns arrive: rising plucks
    add(pluck(62 + [0, 2, 4, 5, 7, 9, 11][i] + 12), G - 0.2 + i * B / 2, 0.3, pan=-0.6 + i * 0.2, send=0.4)

# ---------------- "Available now" ----------------
add(boom(), at(84), 1.0)
add(crash(), at(84), 0.6, send=0.25)
add(bell(86, 2.0), at(84), 0.3, send=0.7)
add(bell(90, 2.0), at(84), 0.2, send=0.7)

# ---------------- ending: final chord rings out ----------------
add(pad_chord([50, 57, 62, 66, 69, 74, 78], DUR - at(100), bright=1.3), at(100), 0.5, send=0.9)
add(bass(38, 4.0), at(100), 0.5)
add(bell(74, 3.0), at(100), 0.3, send=0.8)
add(bell(81, 3.0), at(100) + B, 0.22, send=0.8)
add(bell(86, 3.0), at(100) + 2 * B, 0.18, send=0.8)
add(crash(), at(100), 0.3, send=0.25)

# ---------------- reverb (FFT convolution) ----------------
def reverb(x, seconds=2.4, seed=1):
    r = np.random.default_rng(seed)
    t = np.arange(int(seconds * SR)) / SR
    ir = r.standard_normal(len(t)) * np.exp(-t / (seconds / 6.5))
    ir[: int(0.012 * SR)] = 0
    ir = stft_filter(ir, lowpass(5000))
    ir /= np.sqrt(np.sum(ir ** 2))
    n = len(x) + len(ir)
    nfft = 1 << (n - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[: len(x)]
    return y

L += reverb(FX_L, seed=1) * 0.6
R += reverb(FX_R, seed=2) * 0.6

mix = np.stack([L, R], 1)
mix = np.tanh(mix * 0.9) / 0.9
# fade the last two seconds
fade = np.ones(N)
fs = int(2.0 * SR)
fade[-fs:] = np.linspace(1, 0, fs) ** 1.5
mix *= fade[:, None]
mix /= np.max(np.abs(mix)) / 0.89
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "music.wav")
with wave.open(out, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
print("wrote", out)
