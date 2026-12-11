"""Remove the white partner-logo strip (rows 1780-1919) from the original cut.
Per column: if the colour just above the strip is the grey paper, continue the
paper texture (feathered); if it is a solid wipe colour (purple, dark, grey bar),
mirror the rows above it downwards. Usage: python remove_strip.py ORIG.mp4 OUT.mp4 SECONDS"""
import sys, subprocess, numpy as np
from PIL import Image
src, dst, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
W, H, Y0 = 1080, 1920, 1780
tex = np.array(Image.open(__import__('os').path.join(__import__('os').path.dirname(__file__), '..', 'assets/img/bg-texture.jpg')).convert('RGB')).astype(np.float32)
FEATHER = 36
# one-frame zoom pops in the original that read as glitches: show the frame before instead
HOLD = {232: 231}
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-t', str(dur), '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '12', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
ramp = np.linspace(0, 1, FEATHER)[:, None, None]
n = 0
prev = None
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
    if n in HOLD and prev is not None: f = prev.copy()
    prev = f
    t = n / 30.0
    edge = np.median(f[Y0 - 20:Y0 - 8], axis=0)       # (W,3) colour just above strip
    sat = edge.max(1) - edge.min(1); lum = edge.mean(1)
    paper = (sat < 20) & (lum > 118) & (lum < 195)
    if 11.8 <= t <= 12.95: paper[:] = True             # illustration touches the strip: fade it into paper
    out = f.copy()
    # paper columns: texture below, feathered blend above the old strip edge
    out[Y0:, paper] = tex[Y0:, paper]
    blend = f[Y0 - FEATHER:Y0] * (1 - ramp) + tex[Y0 - FEATHER:Y0] * ramp
    out[Y0 - FEATHER:Y0, paper] = blend[:, paper]
    # solid columns (wipes, purple cards): mirror the rows above so the texture carries on
    solid = ~paper
    S = Y0 - 8
    mirror = f[S - (H - S):S][::-1]
    out[S:, solid] = mirror[:, solid]
    enc.stdin.write(out.clip(0, 255).astype(np.uint8).tobytes())
    n += 1
enc.stdin.close(); enc.wait(); print('frames', n)
