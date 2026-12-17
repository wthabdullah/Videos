"""Bake the two recycled-paper plates once: colour.jpg (opaque) and height.png (16-bit).
Base relief and mottling from ambientCG Paper002 (CC0); fibres and flecks added with a seeded RNG.
Usage: python3 -I bake_paper.py <Paper002 dir> <out dir>"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
W, H = 1296, 2304


def load(name, mode):
    im = Image.open(os.path.join(src, f"Paper002_2K-JPG_{name}.jpg")).convert(mode)
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - H) // 2
    return np.asarray(im.crop((l, t, l + W, t + H)), dtype=np.float32) / 255.0


lum = load("Color", "L")
disp = load("Displacement", "L")


def norm(a):
    a = a - a.mean()
    return a / (np.abs(a).max() + 1e-6)


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0


# Large-scale mottling: blur the source luminance so it reads as pulp density, not print noise.
mott = norm(np.asarray(Image.fromarray((lum * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)), np.float32))
fine = norm(lum - np.asarray(Image.fromarray((lum * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32) / 255.0)


def bake(name, base_hex, seed, n_fibres, flen, fwidth, lift, fleck_cols, n_flecks, mott_amt):
    rng = np.random.default_rng(seed)
    base = hexrgb(base_hex)
    value = 1.0 + mott_amt * mott + 0.025 * fine          # 4 to 6 % mottling
    col = np.clip(base[None, None, :] * value[..., None], 0, 1)
    height = 0.55 + 0.30 * norm(disp) + 0.05 * mott

    # Fibres: thin, slightly curved strands, lighter than the base and raised.
    fib = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(fib)
    for _ in range(n_fibres):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        L = rng.uniform(*flen)
        a = rng.uniform(0, np.pi)
        bend = rng.uniform(-0.6, 0.6)
        pts = []
        for k in range(7):
            u = k / 6
            ang = a + bend * (u - 0.5)
            pts.append((x + np.cos(ang) * L * (u - 0.5), y + np.sin(ang) * L * (u - 0.5)))
        d.line(pts, fill=int(rng.uniform(140, 255)), width=int(round(rng.uniform(*fwidth))), joint="curve")
    fibm = np.asarray(fib.filter(ImageFilter.GaussianBlur(0.9)), np.float32) / 255.0
    col = col + (lift * fibm)[..., None] * (1 - col) * 0.9 + (lift * fibm)[..., None] * col * 0.3
    height = height + 0.10 * fibm

    # Flecks: small irregular bits of coloured paper, under 2 % of the area.
    fl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fl)
    for _ in range(n_flecks):
        cx, cy = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(1.2, 4.0)
        k = int(rng.integers(5, 9))
        poly = [(cx + np.cos(2 * np.pi * i / k) * r * rng.uniform(0.5, 1.4),
                 cy + np.sin(2 * np.pi * i / k) * r * rng.uniform(0.5, 1.4)) for i in range(k)]
        c = fleck_cols[int(rng.integers(len(fleck_cols)))]
        fd.polygon(poly, fill=tuple(int(v * 255) for v in hexrgb(c)) + (int(rng.uniform(70, 150)),))
    fla = np.asarray(fl.filter(ImageFilter.GaussianBlur(0.5)), np.float32) / 255.0
    a = fla[..., 3:4]
    col = col * (1 - a) + fla[..., :3] * a
    height = height + 0.06 * a[..., 0]
    cover = (a[..., 0] > 0.3).mean()

    Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(f"{out}/{name}-colour.jpg", quality=93)
    h16 = (np.clip(height, 0, 1) * 65535).astype(np.uint16)
    Image.fromarray(h16).save(f"{out}/{name}-height.png")
    # Browsers decode PNG to 8 bits per channel, so the shader reads height packed as hi/lo bytes in R and G.
    rg = np.stack([(h16 >> 8).astype(np.uint8), (h16 & 255).astype(np.uint8), np.zeros_like(h16, np.uint8)], -1)
    Image.fromarray(rg).save(f"{out}/{name}-height-rg.png")
    print(name, "fleck cover %.2f%%" % (100 * cover), "mean rgb", (col.reshape(-1, 3).mean(0) * 255).astype(int))


bake("plum", "#5D164D", 11, 2200, (20, 80), (1.5, 3.0), 0.075, ["#A7248D", "#A7248D", "#7A2466", "#EE842A"], 520, 0.05)
bake("oat", "#E8DFD0", 23, 3600, (12, 45), (1.5, 2.5), -0.05, ["#9A9590", "#9A9590", "#7E7A78", "#A7248D", "#5D164D", "#EE842A"], 700, 0.045)
