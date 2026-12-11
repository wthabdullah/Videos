"""Synthesise the tail's sound effects and music bed (no third-party samples).
Writes assets/sfx/tail_mix.wav: 12.0 s, 48 kHz stereo, cue times match index.html."""
import numpy as np, wave
SR = 48000
rng = np.random.default_rng(7)
T = 12.0
N = int(T * SR)
mix = np.zeros((N, 2))

def t_(d): return np.arange(int(d * SR)) / SR
def env(n, a, r):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    tt = np.arange(n) / SR; return e * np.exp(-tt / r)
def lp(x, a):  # one-pole low-pass, a in (0,1)
    y = np.zeros_like(x); s = 0.0
    for i, v in enumerate(x): s += a * (v - s); y[i] = s
    return y
def place(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR); sig = sig[: max(0, N - i)]
    l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    mix[i:i + len(sig), 0] += sig * gain * l * 1.414
    mix[i:i + len(sig), 1] += sig * gain * r * 1.414

def whoosh(d=0.5, up=True):
    n = int(d * SR); noise = rng.standard_normal(n)
    sweep = np.linspace(0.02, 0.35, n) if up else np.linspace(0.35, 0.02, n)
    y = np.zeros(n); s = 0.0; s2 = 0.0
    for i in range(n):
        s += sweep[i] * (noise[i] - s); s2 += sweep[i] * (s - s2)
    y = s - s2 * 0.6
    shape = np.sin(np.linspace(0, np.pi, n)) ** 1.5
    return y * shape / (np.abs(y).max() + 1e-9)
def pop():
    tt = t_(0.12); f = 900 * np.exp(-tt * 30) + 260
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env(len(tt), 0.002, 0.03)
def click():
    tt = t_(0.05)
    return (np.sin(2 * np.pi * 2400 * tt) * 0.6 + np.sin(2 * np.pi * 1200 * tt)) * env(len(tt), 0.0005, 0.008)
def tick(f=1500):
    tt = t_(0.08)
    return (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.7 * tt)) * env(len(tt), 0.001, 0.015)
def bell(f, d=1.6):
    tt = t_(d); y = np.zeros(len(tt))
    for k, (m, a, dec) in enumerate([(1, 1, 0.9), (2.76, 0.45, 0.35), (5.4, 0.25, 0.18), (8.9, 0.12, 0.1)]):
        y += a * np.sin(2 * np.pi * f * m * tt) * np.exp(-tt / dec)
    return y * env(len(tt), 0.002, 10) / 1.8
def chime():
    a = bell(1318.5); b = bell(1975.5)
    out = np.zeros(len(a) + int(0.11 * SR)); out[:len(a)] += a; out[int(0.11 * SR):] += b * 0.9
    return out
def boom():
    tt = t_(1.2); f = 90 * np.exp(-tt * 3) + 40
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env(len(tt), 0.004, 0.35)

# ---- music bed: 120 bpm, F - C - Dm - Bb - F - C, soft kick, hats, pad, pluck
bpm = 120; beat = 60 / bpm; bar = 4 * beat
chords = [[53, 57, 60], [48, 55, 64], [50, 57, 62], [46, 53, 62], [53, 57, 60], [48, 55, 64]]
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
bed = np.zeros(N)
for b, ch in enumerate(chords):
    st = b * bar; n = int(bar * SR); tt = np.arange(n) / SR
    pad = np.zeros(n)
    for m in ch:
        for det in (-0.12, 0.12):
            f = hz(m + 12) * (1 + det / 100)
            pad += np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)
    pad *= np.minimum(1, tt / 0.15) * np.minimum(1, (bar - tt) / 0.15) * 0.05
    i = int(st * SR); bed[i:i + n] += pad[: N - i]
    # sub bass on root
    sub = np.sin(2 * np.pi * hz(ch[0] - 12) * tt) * 0.16 * np.minimum(1, tt / 0.05) * np.minimum(1, (bar - tt) / 0.1)
    bed[i:i + n] += sub[: N - i]
    # pluck arpeggio on eighths
    arp = [ch[0] + 24, ch[1] + 24, ch[2] + 24, ch[1] + 24] * 2
    for k, m in enumerate(arp):
        pt = t_(0.35); f = hz(m)
        pl = (np.sin(2 * np.pi * f * pt) + 0.25 * np.sin(2 * np.pi * 2 * f * pt)) * env(len(pt), 0.003, 0.09) * 0.06
        j = int((st + k * beat / 2) * SR); bed[j:j + len(pl)] += pl[: max(0, N - j)]
for k in range(int(T / beat)):
    tk = t_(0.3); f = 110 * np.exp(-tk * 25) + 45
    kick = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(tk), 0.001, 0.12) * 0.35
    j = int(k * beat * SR); bed[j:j + len(kick)] += kick[: max(0, N - j)]
    hn = rng.standard_normal(int(0.04 * SR)); hn = hn - lp(hn, 0.3)
    hat = hn * env(len(hn), 0.001, 0.012) * 0.05
    j = int((k * beat + beat / 2) * SR); bed[j:j + len(hat)] += hat[: max(0, N - j)]
tt = np.arange(N) / SR
bed *= np.minimum(1, tt / 0.4) * np.clip((T - tt) / 1.2, 0, 1)
mix[:, 0] += bed; mix[:, 1] += bed

# ---- cues (seconds, local to the tail) -- keep in step with index.html
place(whoosh(0.6), 0.00, 0.30)             # card flies up
place(pop(), 0.35, 0.30)                    # "Digital Youth Hub"
place(whoosh(0.45), 2.10, 0.22, -0.3)       # screen swap
place(pop(), 2.40, 0.25)
place(click(), 3.40, 0.45)                  # tap on Open VSO LMS
place(whoosh(0.45), 4.30, 0.22, 0.3)
place(pop(), 4.60, 0.25)
place(whoosh(0.45), 6.40, 0.22, -0.3)
place(pop(), 6.70, 0.25)
place(chime(), 7.30, 0.28)                  # certificate badge
place(whoosh(0.5, up=False), 8.50, 0.25)    # card drops away
place(boom(), 8.85, 0.45)                   # "Start today"
for i in range(3): place(tick(1400 + i * 200), 9.05 + i * 0.15, 0.25)
place(pop(), 9.40, 0.2)

peak = np.abs(mix).max(); mix = mix / peak * 0.5  # peak -6 dBFS
pcm = (mix * 32767).astype(np.int16)
with wave.open("assets/sfx/tail_mix.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", mix.shape)
