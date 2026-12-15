"""Writes the reel's scene files. Times are reel seconds; the voiceover plays from 0.35 s into vo.wav."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from art import *

OUT = "/home/user/Videos/reel/gbc"
F = 1 / 30


def cap(id_, lines, top, cls="", size=112, ur=False):
    """lines: list of lists of (text, t, hot). t is local scene time when the word is spoken."""
    out = [f'<div class="cap {cls}" id="{id_}" style="top:{top}px">']
    for ln in lines:
        lsize = size
        if isinstance(ln, tuple):
            lsize, ln = ln
        t0 = ln[0][1]
        words = []
        for text, t, hot in ln:
            k = "wd hot" if hot else "wd"
            words.append(f'<span class="{k}" data-t="{t:.2f}">{text}</span>')
        sep = " "
        style = f"font-size:{lsize}px"
        kind = "ur" if ur else "capw"
        dirattr = ' dir="rtl" lang="ur"' if ur else ""
        out.append(f'<div class="line" data-t="{t0:.2f}"><span class="slab"></span>'
                   f'<span class="tx {kind}" style="{style}"{dirattr}>{sep.join(words)}</span></div>')
    out.append("</div>")
    return "\n".join(out)


def scene(cid, dur, style, body, script):
    return f"""<template>
  <link rel="stylesheet" href="assets/brand.css" />
  <style>
    #root {{ position: absolute; inset: 0; overflow: hidden; }}
{style}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920" data-duration="{dur:.2f}">
{body}
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      const G = window.GBC;
      const $ = (s) => document.querySelector(s);
      const $$ = (s) => document.querySelectorAll(s);
      document.fonts.ready.then(function () {{
{script}
        window.__timelines["{cid}"] = tl;
      }});
    }})();
  </script>
</template>
"""


scenes = {}

# ---------------------------------------------------------------- s01 split screen (0.00 - 1.71)
px = "s01"
notes_base = [(40, 1640, 300, -6), (190, 1600, 300, 8), (60, 1520, 300, 4), (220, 1480, 300, -10), (90, 1420, 300, -2)]
notes_drop = [(160, 1350, 300, 12, 0.30), (60, 1280, 300, -8, 0.62), (210, 1220, 300, 5, 0.95), (110, 1150, 300, -4, 1.30)]
right_base = [("bag", 560, 1580, 220, -8), ("bottle", 760, 1520, 110, 24), ("bottle", 880, 1560, 110, -18),
              ("bagm", 820, 1650, 230, 6), ("bottle", 620, 1480, 100, -30), ("bag", 700, 1700, 240, 10)]
right_drop = [("bottle", 700, 1380, 110, 40, 0.40), ("bagm", 590, 1330, 200, -12, 0.78),
              ("bottle", 860, 1350, 110, -50, 1.05), ("bag", 740, 1240, 200, 8, 1.40)]
svgL = "".join(use(px, "note", x, y, w, r) for x, y, w, r in notes_base)
svgL += "".join(use(px, "note", x, y, w, r, cls="dropL", id_=f"{px}-nd{i}") for i, (x, y, w, r, t) in enumerate(notes_drop))
svgR = "".join(use(px, s, x, y, w, r) for s, x, y, w, r in right_base)
svgR += "".join(use(px, s, x, y, w, r, id_=f"{px}-rd{i}") for i, (s, x, y, w, r, t) in enumerate(right_drop))
body = f"""
    <div id="s01-gl" style="position:absolute;left:0;top:0;width:540px;height:1920px;background:var(--m)"></div>
    <div id="s01-gr" style="position:absolute;left:540px;top:0;width:540px;height:1920px;background:var(--p)"></div>
    <div id="s01-wl" style="position:absolute;left:0;top:0;width:540px;height:1920px;overflow:hidden;transform-origin:270px 1500px">
      <svg width="540" height="1920" viewBox="0 0 540 1920" style="position:absolute;left:0;top:0">{defs(px)}{svgL}</svg>
    </div>
    <div id="s01-wr" style="position:absolute;left:540px;top:0;width:540px;height:1920px;overflow:hidden;transform-origin:270px 1500px">
      <svg width="540" height="1920" viewBox="540 0 540 1920" style="position:absolute;left:0;top:0">{svgR}</svg>
    </div>
    <div id="s01-tl" class="ur" dir="rtl" lang="ur" style="position:absolute;left:110px;top:330px;width:420px;text-align:center;font-size:118px;color:var(--c)">پیسہ کمانا</div>
    <div id="s01-tr1" class="ur" dir="rtl" lang="ur" style="position:absolute;left:560px;top:290px;width:380px;text-align:center;font-size:112px;color:var(--c)">پلینیٹ کو</div>
    <div id="s01-tr2" class="ur" dir="rtl" lang="ur" style="position:absolute;left:560px;top:490px;width:380px;text-align:center;font-size:112px;color:var(--c)">بچانا؟</div>
    <div id="s01-ya" style="position:absolute;left:430px;top:760px;width:220px;height:220px;border-radius:50%;background:var(--o);border:8px solid var(--p);display:flex;align-items:center;justify-content:center">
      <span class="ur" dir="rtl" lang="ur" style="font-size:120px;color:var(--p);line-height:1;margin-top:-30px">یا</span>
    </div>"""
script = """
        G.punch(tl, "#s01-wl", 1.71, 1.0, 1.08);
        G.punch(tl, "#s01-wr", 1.71, 1.0, 1.08);
        tl.fromTo("#s01-tl", { scale: 1.06 }, { scale: 1, duration: 6 * G.F, ease: "power4.out" }, 0);
""" + "".join(f'        G.drop(tl, "#s01-nd{i}", {t});\n' for i, (*_, t) in enumerate(notes_drop)) \
    + "".join(f'        G.drop(tl, "#s01-rd{i}", {t});\n' for i, (*_, t) in enumerate(right_drop)) + """
        G.slam(tl, "#s01-ya", 0.73);
        G.slam(tl, "#s01-tr1", 0.89);
        G.slam(tl, "#s01-tr2", 1.29);
"""
scenes["s01"] = (1.71, "", body, script)

# ---------------------------------------------------------------- s02 merge + ONE (1.71 - 3.90)
px = "s02"
pileL = [(140, 1640, 300, -6), (300, 1600, 300, 8), (160, 1520, 300, 4), (330, 1470, 300, -10), (200, 1400, 300, 12)]
pileR = [("bag", 520, 1580, 220, -8), ("bottle", 700, 1500, 110, 24), ("bottle", 820, 1560, 110, -18),
         ("bagm", 760, 1650, 230, 6), ("bottle", 560, 1440, 100, -30), ("bag", 640, 1700, 240, 10), ("bottle", 650, 1330, 110, 40)]
sL = "".join(use(px, "note", x, y, w, r) for x, y, w, r in pileL)
sR = "".join(use(px, s, x, y, w, r) for s, x, y, w, r in pileR)
g1 = cap("s02-c1", [[("YOU", .60, 0), ("HAVE", .74, 0), ("TO", .86, 0)], [("PICK", .98, 1)]], 590, size=112)
g2 = cap("s02-c2", [[("ONLY", 1.18, 0)]], 590, size=112)
body = f"""
    <div id="s02-gl" style="position:absolute;inset:0;background:var(--m)"></div>
    <div id="s02-flood" style="position:absolute;inset:0;background:var(--p);clip-path:inset(0 0 0 50%)"></div>
    <svg id="s02-pl" width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;left:0;top:0">{defs(px)}{sL}</svg>
    <svg id="s02-pr" width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;left:0;top:0">{sR}</svg>
    <svg id="s02-crack" width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;left:0;top:0">
      <polyline points="540,0 560,180 520,360 566,560 516,780 562,1000 522,1220 560,1460 530,1700 548,1920" fill="none" stroke="#FFFFFF" stroke-width="14" stroke-linejoin="round"/>
    </svg>
    <div id="s02-ur" class="ur" dir="rtl" lang="ur" style="position:absolute;left:0;right:0;top:330px;text-align:center;font-size:124px;color:var(--c)">کس نے کہا</div>
    {g1}
    {g2}
    <div id="s02-one" class="hero" style="position:absolute;left:0;right:0;top:760px;text-align:center;font-size:300px;color:var(--o)">ONE?</div>"""
script = """
        tl.fromTo("#s02-crack", { opacity: 1 }, { opacity: 0, duration: 5 * G.F, ease: "power2.in" }, 0.12);
        tl.fromTo("#root", { x: -10 }, { x: 0, duration: 6 * G.F, ease: "elastic.out(1, 0.4)" }, 0);
        tl.fromTo("#s02-flood", { clipPath: "inset(0px 0px 0px 540px)" }, { clipPath: "inset(0px 0px 0px 0px)", duration: 12 * G.F, ease: "power3.out" }, 0.12);
        tl.fromTo("#s02-pl", { x: -60 }, { x: 0, duration: 12 * G.F, ease: "power3.out" }, 0.12);
        tl.fromTo("#s02-pr", { x: 60 }, { x: 0, duration: 12 * G.F, ease: "power3.out" }, 0.12);
        G.slam(tl, "#s02-ur", 0);
        G.cap(tl, $("#s02-c1"), 0.58, 1.16);
        G.cap(tl, $("#s02-c2"), 1.16, 2.19);
        G.slam(tl, "#s02-one", 1.45, { from: 1.4 });
        G.punch(tl, "#s02-pl", 2.19, 1.0, 1.04);
"""
scenes["s02"] = (2.19, "", body, script)

# ---------------------------------------------------------------- s04 three tiles (7.70 - 11.55)
u1 = cap("s04-u1", [[("ایک", .14, 0), ("مسئلہ", .25, 1)]], 310, ur=True, size=120)
u2 = cap("s04-u2", [[("اس", .70, 0), ("کا", 1.05, 0), ("حل", 1.21, 1)]], 310, ur=True, size=120)
u3 = cap("s04-u3", [[("اور", 1.53, 0), ("اس", 2.01, 0), ("سے", 2.15, 0)]], 310, ur=True, size=120)
u4 = cap("s04-u4", [[("ایک", 2.39, 0), ("پورا", 2.73, 0), ("بزنس", 2.99, 1)]], 310, ur=True, size=120)
tiles = [("01", "PROBLEM", "مسئلہ", "var(--m)", 620), ("02", "SOLUTION", "حل", "var(--p)", 870), ("03", "BUSINESS", "بزنس", "var(--m)", 1120)]
tile_html = ""
for i, (n, k, u, bg, y) in enumerate(tiles):
    tile_html += f"""
    <div id="s04-t{i}" style="position:absolute;left:150px;top:{y}px;width:780px;height:190px;border-radius:26px;background:{bg};border:8px solid var(--p);transform-origin:50% 50%">
      <div class="mono" style="position:absolute;left:40px;top:34px;font-size:44px;color:var(--c)">{n} {k}</div>
      <div style="position:absolute;left:40px;top:100px;width:150px;height:56px;border:5px dashed var(--c);border-radius:10px;opacity:.7"></div>
      <div class="ur" dir="rtl" lang="ur" style="position:absolute;right:44px;top:-22px;font-size:110px;color:var(--c)">{u}</div>
    </div>"""
body = f"""
    <div style="position:absolute;inset:0;background:var(--c)"></div>
    <svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;left:0;top:0">
      <path id="s04-a0" d="M540 818 L540 866 M518 846 L540 868 L562 846" fill="none" stroke="#5D164D" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
      <path id="s04-a1" d="M540 1068 L540 1116 M518 1096 L540 1118 L562 1096" fill="none" stroke="#5D164D" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    {tile_html}
    {u1}{u2}{u3}{u4}"""
script = """
        G.cap(tl, $("#s04-u1"), 0.12, 0.70);
        G.cap(tl, $("#s04-u2"), 0.70, 1.53);
        G.cap(tl, $("#s04-u3"), 1.53, 2.39);
        G.cap(tl, $("#s04-u4"), 2.39, 3.50);
        G.slam(tl, "#s04-t0", 0.25);
        G.draw(tl, $("#s04-a0"), 1.00, 0.2);
        G.slam(tl, "#s04-t1", 1.21);
        G.draw(tl, $("#s04-a1"), 2.60, 0.2);
        G.slam(tl, "#s04-t2", 2.85);
        tl.to(["#s04-t1", "#s04-t2", "#s04-a0", "#s04-a1"], { opacity: 0, duration: 4 * G.F, ease: "power2.in" }, 3.52);
        tl.to("#s04-t0", { scale: 11, duration: 10 * G.F, ease: "power3.in" }, 3.52);
"""
scenes["s04"] = (3.85, "", body, script)

# ---------------------------------------------------------------- s05 problem (11.55 - 15.25)
px = "s05"
pile = [("bag", 520, 1270, 200, -8), ("bottle", 700, 1230, 100, 30), ("bagm", 640, 1300, 220, 6),
        ("bottle", 820, 1280, 100, -24), ("bottle", 580, 1200, 96, -60), ("bag", 760, 1180, 180, 12),
        ("bottle", 690, 1120, 100, 80), ("bagm", 860, 1330, 170, -10), ("bottle", 520, 1360, 100, 70)]
sp = "".join(use(px, s, x, y, w, r) for s, x, y, w, r in pile)
bricks = "".join(f'<path d="M0 {y} L1080 {y}" stroke="#5D164D" stroke-width="4" opacity=".55"/>' for y in range(860, 1380, 70))
bricks += "".join(f'<path d="M{x + (35 if (j % 2) else 0)} {860 + j*70} L{x + (35 if (j % 2) else 0)} {930 + j*70}" stroke="#5D164D" stroke-width="4" opacity=".55"/>'
                  for j in range(7) for x in range(70, 1080, 140))
g1 = cap("s05-c1", [[("IN", .08, 0), ("THIS", .20, 0)], [("COURSE", .26, 1)], [("WE", .40, 0), ("TEACH", .52, 0)]], 280, size=112)
g2 = cap("s05-c2", [[("YOU", .70, 0), ("HOW", .88, 0), ("TO", 1.06, 0)], [("IDENTIFY", 1.20, 1)]], 280, size=112)
g3 = cap("s05-c3", [[("AN", 1.60, 0)], (76, [("ENVIRONMENTAL", 1.86, 0)]), [("PROBLEM", 2.14, 1)]], 280, size=112)
g4 = cap("s05-c4", [[("IN", 2.60, 0), ("YOUR", 2.82, 0)], [("AREA", 2.94, 1)]], 280, size=112)
body = f"""
    <div id="s05-world" style="position:absolute;inset:0;transform-origin:540px 1250px">
      <div style="position:absolute;inset:0;background:var(--c)"></div>
      <svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;left:0;top:0">
        {defs(px)}
        <rect x="-20" y="820" width="1120" height="560" fill="#A7248D" stroke="#5D164D" stroke-width="6"/>
        {bricks}
        <rect x="-20" y="800" width="1120" height="40" fill="#5D164D"/>
        <rect x="-20" y="1380" width="1120" height="560" fill="#5D164D"/>
        <rect x="-20" y="1530" width="1120" height="90" fill="#F6F1E9" stroke="#5D164D" stroke-width="6"/>
        <path d="M60 1575 Q120 1560 180 1575 T300 1575 M520 1575 Q580 1560 640 1575 T760 1575" fill="none" stroke="#A7248D" stroke-width="6" stroke-linecap="round"/>
        {sp}
        <g transform="translate(70 820)">{person(px, "stand", arm_id="s05-arm", head_id="s05-head")}</g>
        <g id="s05-pinw" transform="translate(630 990)">{pin("s05-pin")}</g>
      </svg>
    </div>
    <div id="s05-fill" style="position:absolute;inset:0;background:var(--m)"></div>
    {g1}{g2}{g3}{g4}"""
script = """
        tl.fromTo("#s05-fill", { opacity: 1 }, { opacity: 0, duration: 6 * G.F, ease: "power2.out" }, 0);
        tl.fromTo("#s05-world", { scale: 1.3 }, { scale: 1.05, duration: 12 * G.F, ease: "expo.out" }, 0);
        tl.to("#s05-world", { scale: 1.12, duration: 3.3, ease: "sine.out" }, 0.4);
        tl.fromTo("#s05-arm", { rotation: 0, svgOrigin: "212 228" }, { rotation: -62, svgOrigin: "212 228", duration: 9 * G.F, ease: "back.out(1.6)" }, 1.20);
        tl.fromTo("#s05-head", { rotation: 0, svgOrigin: "160 180" }, { rotation: 6, svgOrigin: "160 180", duration: 8 * G.F, ease: "power3.out" }, 1.15);
        tl.fromTo("#s05-pin", { y: -520, opacity: 0 }, { y: 0, opacity: 1, duration: 10 * G.F, ease: "bounce.out" }, 2.84);
        G.cap(tl, $("#s05-c1"), 0.06, 0.70);
        G.cap(tl, $("#s05-c2"), 0.70, 1.60);
        G.cap(tl, $("#s05-c3"), 1.60, 2.60);
        G.cap(tl, $("#s05-c4"), 2.60, 3.70);
"""
scenes["s05"] = (3.70, "", body, script)

# ---------------------------------------------------------------- s10 the best part (27.60 - 28.65)
body = """
    <div style="position:absolute;inset:0;background:var(--p)"></div>
    <div id="s10-a" class="capw" style="position:absolute;left:0;right:0;top:520px;text-align:center;font-size:110px;color:var(--c)">AND THE</div>
    <div id="s10-b" class="hero" style="position:absolute;left:0;right:0;top:680px;text-align:center;font-size:270px;color:var(--o)">BEST</div>
    <div id="s10-c" class="hero" style="position:absolute;left:0;right:0;top:930px;text-align:center;font-size:270px;color:var(--c)">PART?</div>"""
script = """
        tl.fromTo("#s10-a", { opacity: 0, filter: "blur(6px)" }, { opacity: 1, filter: "blur(0px)", duration: 4 * G.F, ease: "power4.out" }, 0.07);
        G.slam(tl, "#s10-b", 0.17);
        G.slam(tl, "#s10-c", 0.35);
"""
scenes["s10"] = (1.05, "", body, script)

# ---------------------------------------------------------------- s13 sign up + end card (31.88 - 37.00)
c1 = cap("s13-c1", [[("SO", .01, 0)], [("SIGN", .59, 1), ("UP", .93, 0)]], 300, size=120)
c2 = cap("s13-c2", [[("TO", 1.17, 0), ("BECOME", 1.37, 0)], [("A", 1.55, 0)]], 300, size=120)
c3 = cap("s13-c3", [(106, [("CERTIFIED", 1.71, 0)]), [("GREEN", 2.03, 1)]], 300, size=120)
c4 = cap("s13-c4", [(84, [("ENTREPRENEUR", 2.35, 0)]), [("TODAY", 2.67, 1)]], 300, size=120)
logo_card = """
      <div id="s13-logos" style="position:absolute;left:110px;top:1010px;width:860px;height:440px;background:#FFFFFF;border-radius:28px">
        <img src="assets/logos/vso-standard.png" style="position:absolute;left:10px;top:0px;width:440px;height:220px;object-fit:contain" />
        <img src="assets/logos/pmyp.png" style="position:absolute;left:500px;top:18px;width:320px;height:200px;object-fit:contain" />
        <div style="position:absolute;left:40px;right:40px;top:226px;height:4px;background:#F6F1E9"></div>
        <img src="assets/logos/ukid.png" style="position:absolute;left:24px;top:246px;width:470px;height:170px;object-fit:contain" />
        <img src="assets/logos/bargad.png" style="position:absolute;left:560px;top:252px;width:260px;height:160px;object-fit:contain" />
      </div>"""
body = f"""
    <div style="position:absolute;inset:0;background:var(--c)"></div>
    <div id="s13-cert" style="position:absolute;left:170px;top:760px;width:740px;height:520px;background:#FFFFFF;border:6px dashed var(--p);border-radius:20px;display:flex;align-items:center;justify-content:center;text-align:center">
      <div class="mono" style="font-size:42px;color:var(--p);line-height:1.4">CERTIFICATE<br/>IMAGE TO COME</div>
    </div>
    {c1}{c2}{c3}{c4}
    <div id="s13-end" style="position:absolute;inset:0;background:var(--p);clip-path:inset(100% 0 0 0)">
      <div id="s13-cta1" class="hero" style="position:absolute;left:0;right:0;top:330px;text-align:center;font-size:190px;color:var(--o)">SIGN UP</div>
      <div id="s13-cta2" class="hero" style="position:absolute;left:0;right:0;top:520px;text-align:center;font-size:190px;color:var(--o)">TODAY</div>
      <div id="s13-url" style="position:absolute;left:150px;right:150px;top:800px;padding:16px 0;text-align:center;border:4px dashed var(--c);border-radius:14px">
        <div class="mono" style="font-size:52px;color:var(--c);letter-spacing:0.02em;text-transform:none">pmyp.gov.pk/VSO</div>
        <div class="mono" style="font-size:40px;color:var(--c);opacity:.75;margin-top:4px">URL TO CONFIRM</div>
      </div>
      {logo_card}
    </div>
    <div id="s13-loopL" style="position:absolute;left:0;top:0;width:540px;height:1920px;background:var(--m)"></div>"""
script = """
        tl.fromTo("#s13-cert", { y: 900, rotation: 8 }, { y: 0, rotation: -3, duration: 12 * G.F, ease: "expo.out" }, 1.71);
        G.cap(tl, $("#s13-c1"), 0.01, 1.17);
        G.cap(tl, $("#s13-c2"), 1.17, 1.71);
        G.cap(tl, $("#s13-c3"), 1.71, 2.35);
        G.cap(tl, $("#s13-c4"), 2.35, 3.40);
        tl.fromTo("#s13-end", { clipPath: "inset(100% 0% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 9 * G.F, ease: "power3.out" }, 3.38);
        G.slam(tl, "#s13-cta1", 3.50);
        G.slam(tl, "#s13-cta2", 3.62);
        tl.fromTo("#s13-url", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 6 * G.F, ease: "power4.out" }, 3.80);
        tl.fromTo("#s13-logos", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 8 * G.F, ease: "expo.out" }, 3.90);
        tl.fromTo("#s13-loopL", { x: -540 }, { x: 0, duration: 8 * G.F, ease: "power3.in" }, 4.84);
"""
scenes["s13"] = (5.12, "", body, script)

os.makedirs(f"{OUT}/compositions", exist_ok=True)
for cid, (dur, style, body, script) in scenes.items():
    open(f"{OUT}/compositions/{cid}.html", "w").write(scene(cid, dur, style, body, script))

# ---------------------------------------------------------------- root
slots = [("s01", 0.00, 1.71), ("s02", 1.71, 2.19), ("s04", 7.70, 3.85), ("s05", 11.55, 3.70),
         ("s10", 27.60, 1.05), ("s13", 31.88, 5.12)]
hosts = "\n".join(
    f'      <div id="{c}" data-composition-id="{c}" data-composition-src="compositions/{c}.html" data-start="{s:.2f}" '
    f'data-duration="{d:.2f}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920"></div>'
    for c, s, d in slots)
root = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <link rel="stylesheet" href="assets/brand.css" />
    <script src="assets/gbc.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #F6F1E9; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="37.00" data-width="1080" data-height="1920">
      <div id="ground" style="position:absolute;inset:0;background:#F6F1E9"></div>
{hosts}
      <audio id="vo" class="clip" src="assets/audio/vo.wav" data-start="0" data-media-start="0.35" data-duration="35.57" data-track-index="5" data-volume="1"></audio>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(f"{OUT}/index.html", "w").write(root)
print("ok", list(scenes))
