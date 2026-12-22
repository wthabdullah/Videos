"""Bakes the surface plates for the looks that need new ones -> reel-kit/assets/tex/.
Seeded and deterministic: same plates every run. 1296x2304 (1080x1920 plus 10% bleed for drift).
Run: python3 reel-kit/tools/bake_textures.py"""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "tex")
W, H = 1296, 2304


def noise(seed, scale, w=W, h=H):
    """Smooth value noise: random grid upscaled with bicubic filtering."""
    r = np.random.default_rng(seed)
    g = r.random((max(2, h // scale), max(2, w // scale))).astype(np.float32)
    return np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255


def fibres(seed, n, length, w=W, h=H, horizontal=0.0):
    """Short paper fibres: thin random strokes, returned as a 0..1 mask."""
    r = np.random.default_rng(seed)
    im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y = r.random() * w, r.random() * h
        a = r.normal(0, 0.35) if horizontal else r.random() * np.pi
        L = length * (0.4 + r.random())
        d.line([(x, y), (x + np.cos(a) * L, y + np.sin(a) * L)], fill=int(90 + r.random() * 120), width=1)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255


def save(name, rgb):
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).save(f"{OUT}/{name}", quality=90)
    print("wrote", name)


def tint(base, *layers):
    out = np.ones((H, W, 3), np.float32) * np.array(base, np.float32)
    for amt, m in layers: out *= (1 + amt * (m[..., None] - 0.5))
    return out


# notebook: a school exercise book page. Cream, faint plum rules every 64 px, a magenta margin at x=230.
nb = tint((246, 241, 230), (0.05, noise(11, 180)), (0.03, noise(12, 24)))
nb -= fibres(13, 2600, 14)[..., None] * 10
im = Image.fromarray(np.clip(nb, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
for y in range(192 + 150, H, 64):                      # rules start below the top band
    d.line([(0, y), (W, y)], fill=(93, 22, 77, 38), width=2)
d.line([(108 + 150, 0), (108 + 150, H)], fill=(167, 36, 141, 120), width=3)
for k, y in enumerate((192 + 360, 192 + 960, 192 + 1560)):   # three punched holes on the left
    d.ellipse([108 + 36, y - 20, 108 + 76, y + 20], fill=(222, 212, 196, 255), outline=(93, 22, 77, 40), width=2)
save("notebook-sheet.jpg", np.asarray(im, np.float32))

# kraft: brown packing paper with long fibres and darker speckles
kr = tint((182, 142, 98), (0.16, noise(21, 260)), (0.08, noise(22, 40)), (0.05, noise(23, 6)))
kr -= fibres(24, 9000, 22, horizontal=1)[..., None] * np.array([28, 24, 20])
r = np.random.default_rng(25); sp = np.zeros((H, W), np.float32)
idx = r.integers(0, H * W, 5000); sp.flat[idx] = 1
sp = np.asarray(Image.fromarray((sp * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
kr -= sp[..., None] * 160
save("kraft-sheet.jpg", kr)

# chalk: a deep plum board with faint horizontal eraser smears of old chalk
def streaks(seed, sx, sy):
    r = np.random.default_rng(seed)
    g = r.random((H // sy, W // sx)).astype(np.float32)
    return np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
ch = tint((40, 17, 36), (0.22, noise(31, 320)), (0.06, noise(32, 30)))
smear = np.clip(streaks(33, 260, 46) * 1.5 - 0.75, 0, 1) * np.clip(noise(34, 14) * 1.3 - 0.15, 0, 1)
smear = np.asarray(Image.fromarray((smear * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
ch += smear[..., None] * np.array([34, 30, 34])
ch += (noise(35, 3) - 0.5)[..., None] * 8
save("chalk-sheet.jpg", ch)

# poster: flat brand fields need no plate, only a fine print grain (shared grain-512.png covers it)
