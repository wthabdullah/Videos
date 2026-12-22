"""Screenshots lib/sampler.html in every look and frame -> one comparison sheet.
Run: python3 reel-kit/tools/sample_looks.py [out.jpg]   (default reel-kit/looks.jpg)"""
import os, sys, subprocess, json
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else f"{KIT}/looks.jpg"
LOOKS = ["press", "notebook", "poster", "kraft", "chalk"]
JS = r"""
const { chromium } = require('playwright');
(async () => {
  const [kit, outdir, looks] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const look of JSON.parse(looks)) for (const f of [1, 2, 3]) {
    await p.goto(`file://${kit}/lib/sampler.html?look=${look}&frame=${f}`);
    await p.waitForSelector('body[data-ready]'); await p.waitForTimeout(200);
    await p.screenshot({ path: `${outdir}/${look}-${f}.png` });
  }
  await b.close();
})();
"""
tmp = os.environ.get("TMPDIR", "/tmp") + "/looks"; os.makedirs(tmp, exist_ok=True)
open(f"{tmp}/shot.js", "w").write(JS)
subprocess.run(["node", f"{tmp}/shot.js", KIT, tmp, json.dumps(LOOKS)], check=True, env={**os.environ, "NODE_PATH": subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()})
from PIL import Image, ImageDraw, ImageFont
w, h, pad, lab = 300, 533, 14, 56
sheet = Image.new("RGB", (pad + 3 * (w + pad) + 190, pad + len(LOOKS) * (h + pad)), (24, 22, 26))
d = ImageDraw.Draw(sheet)
try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
except OSError: font = ImageFont.load_default()
for r, look in enumerate(LOOKS):
    y = pad + r * (h + pad)
    d.text((pad, y + h // 2 - 16), look.upper(), fill=(238, 132, 42), font=font)
    for c in range(3):
        sheet.paste(Image.open(f"{tmp}/{look}-{c + 1}.png").resize((w, h)), (190 + c * (w + pad), y))
sheet.save(OUT, quality=88)
print("wrote", OUT)
