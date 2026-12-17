"""Bake each sheet's surface slope once (what the shader used to compute per pixel).
R,G = slope x,y scaled to [-2,2] -> 0..255. Usage: python3 -I bake_grad.py <tex dir>"""
import sys, numpy as np
from PIL import Image
d = sys.argv[1]
for name in ("plum", "oat"):
    h = np.asarray(Image.open(f"{d}/{name}-height.png"), np.float64) / 65535.0 * 0.22
    e = 2
    gx = (np.roll(h, -e, 1) - np.roll(h, e, 1)) / (2 * e)
    gy = (np.roll(h, -e, 0) - np.roll(h, e, 0)) / (2 * e)
    tx, ty = gx * 112.0, gy * 112.0               # 112 = relief 7 x 16, as tuned in the live shader
    enc = lambda t: np.clip((t / 4.0 + 0.5) * 255.0 + 0.5, 0, 255).astype(np.uint8)
    rgb = np.stack([enc(tx), enc(ty), np.full_like(enc(tx), 128)], -1)
    Image.fromarray(rgb).save(f"{d}/{name}-slope.png")
    print(name, "slope p99", np.percentile(np.abs(tx), 99).round(3), "clipped %", (np.abs(tx) > 2).mean() * 100)
