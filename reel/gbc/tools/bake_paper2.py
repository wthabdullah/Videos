"""Bakes the reel's paper, fully procedural and seeded (no source images), so every run gives the same files.

Outputs in assets/tex/:
  plum-sheet.jpg, oat-sheet.jpg   the two dyed recycled stocks (colour only; 1296x2304, a margin for the camera drift)
  tooth.png                       grey relief of the paper surface, mean 128; laid over everything with soft-light,
                                  so ink and paper share one surface
  newsprint.jpg                   the newspaper stock for the hook's paper and the lifafay
  ink-orange.png, ink-cream.png, ink-plum.png   ink tiles for pressed words: density drift and a few starved specks
Usage: python3 tools/bake_paper2.py
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "tex")
W, H = 1296, 2304


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0


def gblur(a, sigma):
    """Gaussian blur through the FFT (wraps at the edges, which is fine for noise)."""
    hh, ww = a.shape
    fy = np.fft.fftfreq(hh)[:, None]
    fx = np.fft.rfftfreq(ww)[None, :]
    k = np.exp(-2 * (np.pi ** 2) * (sigma ** 2) * (fx ** 2 + fy ** 2))
    return np.fft.irfft2(np.fft.rfft2(a) * k, s=a.shape).astype(np.float32)


def unit(a):
    a = a - a.mean()
    return a / (a.std() + 1e-9)


def fbm(rng, shape, sigmas, weights):
    out = np.zeros(shape, np.float32)
    for s, w in zip(sigmas, weights):
        out += w * unit(gblur(rng.standard_normal(shape).astype(np.float32), s))
    return unit(out)


def fibres(rng, shape, n, length, width, ss=3):
    """Short, slightly curved fibres drawn supersampled; returns a 0..1 coverage map."""
    hh, ww = shape
    im = Image.new("L", (ww * ss, hh * ss), 0)
    d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y = rng.uniform(0, ww) * ss, rng.uniform(0, hh) * ss
        L = rng.uniform(*length) * ss
        a = rng.uniform(0, np.pi)
        bend = rng.uniform(-0.9, 0.9)
        pts = []
        for k in range(6):
            u = k / 5 - 0.5
            ang = a + bend * u
            pts.append((x + np.cos(ang) * L * u, y + np.sin(ang) * L * u))
        d.line(pts, fill=int(rng.uniform(110, 255)), width=max(1, int(round(rng.uniform(*width) * ss))), joint="curve")
    im = im.resize((ww, hh), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255.0


def specks(rng, shape, n, radius, ss=3):
    hh, ww = shape
    im = Image.new("L", (ww * ss, hh * ss), 0)
    d = ImageDraw.Draw(im)
    for _ in range(n):
        cx, cy = rng.uniform(0, ww) * ss, rng.uniform(0, hh) * ss
        r = rng.uniform(*radius) * ss
        k = int(rng.integers(5, 9))
        poly = [(cx + np.cos(2 * np.pi * i / k) * r * rng.uniform(0.55, 1.35),
                 cy + np.sin(2 * np.pi * i / k) * r * rng.uniform(0.55, 1.35)) for i in range(k)]
        d.polygon(poly, fill=int(rng.uniform(120, 255)))
    im = im.resize((ww, hh), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255.0


def over(col, cov, rgb, alpha):
    a = (cov * alpha)[..., None]
    return col * (1 - a) + rgb[None, None, :] * a


def save_rgb(a, name, q=95):
    # 4:4:4 chroma: saturated plum shows 4:2:0 blocks
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name), quality=q, subsampling=0)


def sheet(name, base_hex, seed, mott, warm_hex, fib_light, fib_dark, fib_cols, fleck_cols, n_fleck, drift=0.10):
    rng = np.random.default_rng(seed)
    shape = (H, W)
    base = hexrgb(base_hex)
    # Pulp density: soft clouds at three scales, a few per cent either way.
    m = fbm(rng, shape, (160, 60, 18), (1.0, 0.55, 0.25))
    col = base[None, None, :] * (1 + mott * m)[..., None]
    # Dye drift: a second cloud pulls the hue a touch toward a warmer or cooler neighbour.
    w = fbm(rng, shape, (220, 90), (1.0, 0.5))
    col = col + (hexrgb(warm_hex) - base)[None, None, :] * (drift * np.clip(w, -2, 2))[..., None]
    # Fibres: short and fine. Most a shade lighter (undyed fibre at the surface), some a shade darker.
    lf = fibres(rng, shape, fib_light[0], (4, 16), (0.7, 1.3))
    col = col + (lf * fib_light[1])[..., None] * (1 - col)
    df = fibres(rng, shape, fib_dark[0], (4, 14), (0.6, 1.1))
    col = col * (1 - (df * fib_dark[1])[..., None])
    for c, n, a in fib_cols:                       # the odd coloured fibre from other recycled stock
        col = over(col, fibres(rng, shape, n, (5, 18), (0.7, 1.2)), hexrgb(c), a)
    for c, n, a in fleck_cols:                     # inclusions: tiny, rare
        col = over(col, specks(rng, shape, n, (0.5, 1.6)), hexrgb(c), a)
    save_rgb(col, f"{name}-sheet.jpg")
    mean = (np.clip(col, 0, 1).reshape(-1, 3).mean(0) * 255).astype(int)
    print(name, "mean rgb", mean, "target", (base * 255).astype(int))


def tooth():
    rng = np.random.default_rng(5)
    shape = (H, W)
    fine = unit(gblur(rng.standard_normal(shape).astype(np.float32), 0.65))
    felt = unit(gblur(rng.standard_normal(shape).astype(np.float32), 2.2))
    cloud = unit(gblur(rng.standard_normal(shape).astype(np.float32), 9.0))
    f_up = fibres(rng, shape, 9000, (5, 22), (0.7, 1.4))
    f_dn = fibres(rng, shape, 5000, (4, 16), (0.6, 1.1))
    t = 0.50 * fine + 0.38 * felt + 0.22 * cloud + 1.6 * f_up - 1.1 * f_dn
    t = t - t.mean()
    g = np.clip(128 + 11.0 * t / (t.std() + 1e-9), 0, 255)
    Image.fromarray(g.astype(np.uint8)).save(os.path.join(OUT, "tooth.png"), optimize=True)
    print("tooth std", float(g.std()))


def newsprint():
    rng = np.random.default_rng(31)
    shape = (1024, 1024)
    base = hexrgb("#ECE5D6")
    m = fbm(rng, shape, (90, 30, 8), (1.0, 0.5, 0.3))
    col = base[None, None, :] * (1 + 0.009 * m)[..., None]
    col = col * (1 - (fibres(rng, shape, 2600, (4, 14), (0.6, 1.0)) * 0.10)[..., None])
    col = over(col, specks(rng, shape, 900, (0.4, 1.1)), hexrgb("#6E6A66"), 0.55)
    col = over(col, fibres(rng, shape, 120, (6, 16), (0.7, 1.0)), hexrgb("#7C8FA6"), 0.35)
    save_rgb(col, "newsprint.jpg", 92)


def ink(name, ink_hex, void_hex, seed, voids):
    """An ink tile: density drifts a few per cent, and a scatter of starved specks shows the stock through."""
    rng = np.random.default_rng(seed)
    shape = (1024, 1024)
    c = hexrgb(ink_hex)
    d = fbm(rng, shape, (40, 10, 2.5), (0.6, 0.6, 0.5))
    col = c[None, None, :] * (1 + 0.016 * d)[..., None]
    sp = specks(rng, shape, voids, (0.45, 1.1))
    col = over(col, sp, hexrgb(void_hex), 0.55)
    rgba = np.concatenate([np.clip(col, 0, 1), np.ones(shape + (1,), np.float32)], -1)
    Image.fromarray((rgba * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, f"ink-{name}.png"), optimize=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    # Formation clouds are kept low: in reflected light good stock looks even; strong clouds read as stains.
    sheet("plum", "#5D164D", 11, 0.024, "#6B1A58",
          fib_light=(7000, 0.10), fib_dark=(3500, 0.10),
          fib_cols=[("#8E3A7C", 900, 0.45), ("#C98AB8", 160, 0.30)],
          fleck_cols=[("#E9C9DC", 90, 0.55), ("#A7248D", 160, 0.6), ("#EE842A", 18, 0.5)],
          n_fleck=0)
    sheet("oat", "#E8DFD0", 23, 0.011, "#EAD9C2", drift=0.05,
          fib_light=(4500, 0.25), fib_dark=(6500, 0.07),
          fib_cols=[("#8C97A6", 420, 0.30), ("#B48A8A", 220, 0.25), ("#9E9385", 900, 0.35)],
          fleck_cols=[("#4A4542", 420, 0.55), ("#6E6A66", 500, 0.45), ("#A7248D", 40, 0.45), ("#5B7FA8", 40, 0.45)],
          n_fleck=0)
    newsprint()
    ink("orange", "#EE842A", "#B45A3C", 41, 380)
    ink("cream", "#F6F1E9", "#C9A8BE", 42, 300)
    ink("plum", "#5D164D", "#FFFFFF", 43, 320)
    ink("magenta", "#A7248D", "#FFFFFF", 44, 320)
