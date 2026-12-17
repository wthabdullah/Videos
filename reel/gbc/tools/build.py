"""Writes the Green Business reel: beats.js, every scene composition and index.html.

Times are reel seconds (voiceover file time minus 0.35 s). Word times come from the forced transcript
(see audio/transcript.md). Run:  python3 tools/build.py [--hook B]
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from art import defs, use, person, M as MAG, O as ORANGE, P as PLUM, C as CREAM, SKIN

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = "B" if "--hook" in sys.argv and sys.argv[sys.argv.index("--hook") + 1] == "B" else "A"
F = 1 / 30
DUR = 37.0
OAT_INK = PLUM
NEWS = "#EDE6D8"      # newsprint
MIX = "#F2BA89"       # orange tint, only for the coins and the Hook B overlap

# ------------------------------------------------------------------ timing (reel seconds)
PULLS = [{"t": 7.40, "frames": 14, "to": "oat"}, {"t": 27.28, "frames": 14, "to": "plum"}]
SHEETS = [{"t": 0, "sheet": "plum"}, {"t": 7.40 + 14 * F, "sheet": "oat"}, {"t": 27.28 + 14 * F, "sheet": "plum"}]

AR, UR = "Archivo GBC", "Noto Nastaliq Urdu"
def hero(id_, t, until, text, ink, baseline, color, depth=0.12):
    return dict(id=id_, t=t, until=until, text=text, font=AR, weight=900, stretch="condensed", size=300, ink=ink,
                x=96, align="left", baseline=baseline, rtl=False, depth=depth, color=color)
def stampw(id_, t, until, text, cx, baseline, size, color=MAG, depth=0.06):
    # Urdu stamp word, centred on cx: stored as right-aligned at cx + half width (worked out in JS via 'centre').
    return dict(id=id_, t=t, until=until, text=text, font=UR, weight=700, stretch="normal", size=size, x=cx, centre=True,
                align="right", baseline=baseline, rtl=True, depth=depth, color=color)

PRESSES = [
    hero("one", 3.20, 3.92, "ONE", 440, 1236, ORANGE, 0.18),
    dict(id="soch", t=6.53, until=7.42, text="سوچ", font=UR, weight=700, stretch="normal", size=190, axis=984,
         after=[{"text": "اسی", "size": 110}], gap=30, align="right", baseline=1200, rtl=True, depth=0.12, color=CREAM),
    stampw("masla", 7.95, 11.42, "مسئلہ", 744, 455, 120),
    stampw("hal", 8.91, 11.42, "حل", 520, 775, 120),
    stampw("bizness", 10.69, 11.42, "بزنس", 296, 1095, 120),
    hero("problem", 13.69, 15.10, "PROBLEM", 800, 700, OAT_INK, 0.07),
    hero("solution", 16.01, 17.08, "SOLUTION", 840, 700, OAT_INK, 0.07),
    hero("business", 19.49, 19.92, "BUSINESS", 840, 700, OAT_INK, 0.07),
    hero("free", 31.41, 31.88, "FREE", 760, 1110, ORANGE, 0.18),
    hero("signup", 32.47, 36.55, "SIGN UP", 700, 560, ORANGE, 0.14),
]
if HOOK == "B":
    PRESSES = [p for p in PRESSES if p["id"] != "one"]

beats = {"fps": 30, "hook": HOOK, "sheets": SHEETS, "pulls": PULLS, "presses": PRESSES}
open(f"{OUT}/assets/data/beats.js", "w").write(
    "/* Single source of timing, written by tools/build.py. Reel seconds = voiceover file seconds - 0.35. */\n"
    "window.BEATS = " + json.dumps(beats, ensure_ascii=False, indent=1) + ";\n")


# ------------------------------------------------------------------ scene wrapper
def scene(cid, start, dur, style, body, script, fonts=True):
    return f"""<template>
  <link rel="stylesheet" href="assets/type.css" />
  <style>
    #root {{ position: absolute; inset: 0; overflow: hidden; }}
    #root .cap {{ position: absolute; left: 96px; font-family: "Archivo GBC", sans-serif; font-weight: 700; font-stretch: 100%;
      letter-spacing: -0.01em; line-height: 1.0; white-space: nowrap; opacity: 0; }}
    #root .urp {{ position: absolute; font-family: "Noto Nastaliq Urdu", serif; font-weight: 700; white-space: nowrap; opacity: 0; }}
    #root .pressed {{ opacity: 0; }}
    #root .print {{ position: absolute; opacity: 0; }}
    #root .photo {{ position: absolute; background: #F6F1E9; padding: 14px; box-shadow: 0 2px 0 rgba(40,10,30,.18); opacity: 0; }}
    #root .photo video, #root .photo img {{ display: block; width: 100%; height: 100%; object-fit: cover; }}
{style}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920" data-duration="{dur:.2f}">
{body}
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      const M = window.MOTION, B = window.BEATS, S = {start:.3f};
      const L = (t) => Math.max(0, t - S);           // reel time -> scene time
      const $ = (s) => document.querySelector("#{cid} " + s) || document.querySelector(s);
      const byId = (id) => B.presses.find((p) => p.id === id);
      function pressWord(id, el) {{
        const p = byId(id); if (!p) return;
        M.placePress(el, p); M.press(tl, el, L(p.t)); M.leave(tl, el, L(p.until));
      }}
      function build() {{
{script}
      }}
      window.__timelines["{cid}"] = tl;
      document.fonts.ready.then(function () {{ return M.fontsFor(B.presses); }}).then(build);
    }})();
  </script>
</template>
"""


def cap(id_, text, top, size=80, color=CREAM, left=96, extra=""):
    return f'<div class="cap" id="{id_}" style="top:{top}px;left:{left}px;font-size:{size}px;color:{color};{extra}">{text}</div>'


def urp(id_, text, right, top, size, color=CREAM):
    return f'<div class="urp" id="{id_}" lang="ur" dir="rtl" style="right:{1080 - right}px;top:{top}px;font-size:{size}px;line-height:{size * 1.9:.0f}px;color:{color}">{text}</div>'


def newsprint_lines(x, y, w, h, gap=26, col="#5D164D", op=0.22, cols=3, seed=1):
    """Grey 'text' lines in columns, deterministic ragged ends."""
    out, cw = [], (w - (cols - 1) * 24) / cols
    for c in range(cols):
        cx = x + c * (cw + 24)
        for i in range(int(h // gap)):
            k = (seed * 97 + c * 31 + i * 17) % 23
            ww = cw * (0.62 + 0.38 * (k / 22)) if (i % 7) != 6 else cw * 0.4
            out.append(f'<rect x="{cx + cw - ww:.0f}" y="{y + i * gap:.0f}" width="{ww:.0f}" height="9" rx="2" fill="{col}" opacity="{op}"/>')
    return "".join(out)


def coin(id_, x, y, r=34):
    return (f'<g id="{id_}"><g transform="translate({x} {y})"><circle r="{r}" fill="{MIX}" stroke="{PLUM}" stroke-width="6"/>'
            f'<circle r="{r - 12}" fill="none" stroke="{PLUM}" stroke-width="4" opacity=".55"/></g></g>')


def news_bag(px, x, y, w, id_=""):
    """A lifafa: a paper bag folded from newspaper. viewBox 0 0 300 360."""
    h = w * 360 / 300
    idattr = f' id="{id_}"' if id_ else ""
    lines = "".join(f'<rect x="{40 + (i * 37) % 30}" y="{120 + i * 22}" width="{150 + (i * 53) % 60}" height="8" rx="2" fill="{PLUM}" opacity=".22"/>'
                    for i in range(9))
    return f"""<g{idattr}><svg x="{x}" y="{y}" width="{w}" height="{h:.0f}" viewBox="0 0 300 360" overflow="visible">
      <path d="M30 70 L270 70 L284 350 L16 350 Z" fill="{NEWS}" stroke="{PLUM}" stroke-width="7" stroke-linejoin="round"/>
      <path d="M30 70 L60 30 L240 30 L270 70" fill="{NEWS}" stroke="{PLUM}" stroke-width="7" stroke-linejoin="round"/>
      <path d="M30 70 Q150 92 270 70" fill="none" stroke="{PLUM}" stroke-width="5"/>
      {lines}
      <rect x="44" y="96" width="120" height="16" rx="3" fill="{PLUM}" opacity=".5"/>
      <path d="M16 350 L50 320 L250 320 L284 350" fill="none" stroke="{PLUM}" stroke-width="4" opacity=".5"/>
    </svg></g>"""


def stamp_box(id_, x, y, w=400, h=220, col=MAG):
    return (f'<svg id="{id_}" class="print" style="left:{x}px;top:{y}px;overflow:visible" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<rect x="5" y="5" width="{w - 10}" height="{h - 10}" rx="22" fill="none" stroke="{col}" stroke-width="10" filter="url(#rough)"/>'
            f'<rect x="22" y="22" width="{w - 44}" height="{h - 44}" rx="12" fill="none" stroke="{col}" stroke-width="3" filter="url(#rough)"/></svg>')


ROUGH = """<svg width="0" height="0" style="position:absolute"><filter id="rough" x="-5%" y="-5%" width="110%" height="110%">
  <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7"/>
  <feDisplacementMap in="SourceGraphic" scale="5"/></filter></svg>"""

scenes = []   # (cid, start, dur, blend, html)

# ------------------------------------------------------------------ 1 hook A: newspaper, two folds, lifafa, coins, ONE
if HOOK == "A":
    S, D = 0.0, 3.95
    top_lines = newsprint_lines(40, 400, 808, 30, cols=3, seed=2)
    bot_lines = newsprint_lines(40, 30, 808, 380, cols=3, seed=5)
    body = f"""
    <div id="np" style="position:absolute;left:96px;top:300px;width:888px;height:880px;perspective:2400px">
      <div id="npBot" style="position:absolute;left:0;top:440px;width:888px;height:440px;transform-style:preserve-3d">
        <div id="npBL" style="position:absolute;left:0;top:0;width:444px;height:440px;background:{NEWS};transform-origin:100% 50%;transform-style:preserve-3d">
          <svg width="444" height="440" style="position:absolute;left:0;top:0;backface-visibility:hidden">{newsprint_lines(30, 30, 384, 380, cols=2, seed=5)}</svg>
          <div style="position:absolute;inset:0;background:{NEWS};transform:rotateY(180deg);backface-visibility:hidden">
            <svg width="444" height="440">{newsprint_lines(30, 30, 384, 380, cols=2, seed=9, op=.12)}</svg></div>
        </div>
        <div id="npBR" style="position:absolute;left:444px;top:0;width:444px;height:440px;background:{NEWS}">
          <svg width="444" height="440">{newsprint_lines(30, 30, 384, 380, cols=2, seed=6)}<rect x="30" y="250" width="384" height="160" fill="{PLUM}" opacity=".16"/></svg>
        </div>
        <div id="npTopBackL" style="position:absolute;left:0;top:0;width:444px;height:440px;background:{NEWS};opacity:0">
          <svg width="444" height="440">{newsprint_lines(30, 30, 384, 380, cols=2, seed=11, op=.12)}</svg></div>
        <div id="npCrease" style="position:absolute;left:0;top:-3px;width:888px;height:6px;background:linear-gradient(#0000,rgba(93,22,77,.25),#0000);opacity:0"></div>
      </div>
      <div id="npTop" style="position:absolute;left:0;top:0;width:888px;height:440px;transform-origin:50% 100%;transform-style:preserve-3d">
        <div style="position:absolute;inset:0;background:{NEWS};backface-visibility:hidden">
          <svg width="888" height="440" style="position:absolute;left:0;top:0">
            <rect x="40" y="28" width="808" height="10" fill="{PLUM}"/><rect x="40" y="46" width="808" height="3" fill="{PLUM}"/>
            {top_lines}
          </svg>
        </div>
        <div style="position:absolute;inset:0;background:{NEWS};transform:rotateX(180deg);backface-visibility:hidden">
          <svg width="888" height="440">{newsprint_lines(40, 30, 808, 380, cols=3, seed=13, op=.12)}</svg></div>
      </div>
      <div id="hl1" class="urp" lang="ur" dir="rtl" style="right:44px;top:24px;font-size:100px;line-height:170px;color:{PLUM}">پیسہ کمانا یا</div>
      <div id="hl2" class="urp" lang="ur" dir="rtl" style="right:44px;top:236px;font-size:100px;line-height:170px;color:{PLUM}">پلینیٹ کو بچانا؟</div>
    </div>
    <svg id="bagScene" width="1080" height="1920" style="position:absolute;left:0;top:0;opacity:0">
      {coin("c1", 700, 900)}{coin("c2", 790, 900)}{coin("c3", 745, 900)}
      {news_bag("h", 552, 700, 392, "bag")}
    </svg>
    {urp("kis", "کس نے کہا", 984, 300, 92)}
    {cap("pick", "You have to pick only", 520, 76)}
    <div id="w-one" class="pressed"></div>
"""
    script = f"""
        M.print(tl, $("#hl1"), L(0.12), true, 12);
        M.print(tl, $("#hl2"), L(0.86), true, 12);
        tl.set($("#np"), {{ opacity: 1 }}, 0);
        // fold one: the top half comes down over the bottom (kis, 1.71)
        tl.to([$("#hl1"), $("#hl2")], {{ opacity: 0, duration: 3 * M.F, ease: "none" }}, L(1.71) + 2 * M.F);
        tl.fromTo($("#npTop"), {{ rotationX: 0 }}, {{ rotationX: -180, duration: 8 * M.F, ease: M.move }}, L(1.71));
        tl.set($("#npTop"), {{ opacity: 0 }}, L(1.71) + 8 * M.F);
        tl.set($("#npTopBackL"), {{ opacity: 1 }}, L(1.71) + 8 * M.F);
        tl.set($("#npBR"), {{ background: "{NEWS}" }}, L(1.71) + 8 * M.F);
        tl.fromTo($("#npCrease"), {{ opacity: 0 }}, {{ opacity: 1, duration: 2 * M.F }}, L(1.71) + 8 * M.F);
        // fold two: the left half over the right (you, 2.31)
        tl.fromTo($("#npBL"), {{ rotationY: 0 }}, {{ rotationY: 180, duration: 8 * M.F, ease: M.move }}, L(2.31));
        tl.set($("#npTopBackL"), {{ opacity: 0 }}, L(2.31));
        // hard cut to the lifafa (pick, 2.69)
        tl.set($("#np"), {{ opacity: 0 }}, L(2.69));
        tl.set($("#bagScene"), {{ opacity: 1 }}, L(2.69));
        // coins drop into the bag (only, 2.89): gravity in, no bounce
        ["#c1", "#c2", "#c3"].forEach((c, i) => {{
          const t = L(2.89) + M.stagger(i, 2, 4);
          tl.fromTo($(c), {{ y: -250, opacity: 1 }}, {{ y: 0, duration: 7 * M.F, ease: "power2.in" }}, t);
        }});
        M.print(tl, $("#kis"), L(1.71), true, 10);
        M.print(tl, $("#pick"), L(2.31), false, 12);
        pressWord("one", $("#w-one"));
        M.leave(tl, [$("#bagScene"), $("#kis"), $("#pick")], L(3.92), 1);
"""
    scenes.append(("hook", S, D, "normal", body, script))
else:
    # Hook B: پیسہ in cream and پلینیٹ in orange, overlapping; the overlap is pressed in MIX on "one".
    S, D = 0.0, 3.95
    body = f"""
    <svg id="hb" width="1080" height="1920" style="position:absolute;left:0;top:0">
      <defs><mask id="mPaisa"><rect width="1080" height="1920" fill="#000"/>
        <text x="984" y="760" text-anchor="start" direction="rtl" font-family="Noto Nastaliq Urdu" font-weight="700" font-size="300" fill="#fff">پیسہ</text></mask></defs>
      <text id="hbP" x="984" y="760" direction="rtl" font-family="Noto Nastaliq Urdu" font-weight="700" font-size="300" fill="{CREAM}" opacity="0">پیسہ</text>
      <text id="hbQ" x="900" y="955" direction="rtl" font-family="Noto Nastaliq Urdu" font-weight="700" font-size="250" fill="{ORANGE}" opacity="0">پلینیٹ</text>
      <g id="hbX" mask="url(#mPaisa)" opacity="0" style="transform-origin:600px 850px">
        <text x="900" y="955" direction="rtl" font-family="Noto Nastaliq Urdu" font-weight="700" font-size="250" fill="{MIX}">پلینیٹ</text></g>
    </svg>
    {urp("kis", "کس نے کہا", 984, 300, 92)}
    {cap("pick", "You have to pick only", 1150, 76)}
"""
    script = """
        tl.fromTo($("#hbP"), { opacity: 0 }, { opacity: 1, duration: 2 * M.F }, L(0.17));
        tl.fromTo($("#hbQ"), { opacity: 0 }, { opacity: 1, duration: 2 * M.F }, L(0.89));
        M.print(tl, $("#kis"), L(1.71), true, 10);
        M.print(tl, $("#pick"), L(2.31), false, 12);
        M.press(tl, $("#hbX"), L(3.20));
        M.leave(tl, [$("#hb"), $("#kis"), $("#pick")], L(3.92), 1);
"""
    scenes.append(("hook", S, D, "normal", body, script))

# ------------------------------------------------------------------ 2 brand line
S, D = 3.95, 3.60
body = f"""
    {cap("b1", "VSO and PMYP’s", 300, 84)}
    {cap("b2", "Green Business course", 392, 76)}
    <div id="ph1" class="photo" style="left:96px;top:520px;width:784px;height:520px;transform:rotate(-1.2deg)">
      <video id="v-soch" class="clip" src="assets/footage/train-soch.mp4" muted playsinline data-start="0.30" data-duration="3.30" data-media-start="0"></video>
    </div>
    <div id="u-isi" class="urp" lang="ur" dir="rtl"></div>
    <div id="u-se" class="urp" lang="ur" dir="rtl"></div>
    <div id="w-soch" class="pressed" lang="ur" dir="rtl"></div>
"""
script = f"""
        M.print(tl, $("#b1"), L(4.16));
        M.print(tl, $("#b2"), L(5.43));
        tl.set($("#ph1"), {{ opacity: 1 }}, L(4.25));
        M.printDown(tl, $("#ph1"), L(4.25), 16);
        // اسی [سوچ] سے on the right axis, sized and spaced from the press itself
        const p = byId("soch"); M.fitPress(p);
        const isi = $("#u-isi"), se = $("#u-se");
        isi.textContent = "اسی"; se.textContent = "سے";
        const mI = M.measure("اسی", p.font, 110, 700, "normal", true), mP = M.measure(p.text, p.font, p.size, 700, "normal", true);
        const mS = M.measure("سے", p.font, 110, 700, "normal", true);
        Object.assign(isi.style, {{ left: (984 - mI.width) + "px", top: (p.baseline - mI.fontBoundingBoxAscent) + "px", fontSize: "110px",
          lineHeight: (mI.fontBoundingBoxAscent + mI.fontBoundingBoxDescent) + "px", color: "{CREAM}" }});
        Object.assign(se.style, {{ left: (p.x - mP.width - 30 - mS.width) + "px", top: (p.baseline - mS.fontBoundingBoxAscent) + "px", fontSize: "110px",
          lineHeight: (mS.fontBoundingBoxAscent + mS.fontBoundingBoxDescent) + "px", color: "{CREAM}" }});
        M.print(tl, isi, L(6.21), true, 8);
        pressWord("soch", $("#w-soch"));
        M.print(tl, se, L(6.86), true, 8);
        M.leave(tl, [$("#b1"), $("#b2"), $("#ph1"), isi, se], L(7.40), 3);
"""
scenes.append(("brand", S, D, "normal", body, script))

# ------------------------------------------------------------------ 3 three stamps (oat, multiply)
S, D = 7.55, 3.95
body = f"""
    {ROUGH}
    {stamp_box("st1", 544, 300)}{stamp_box("st2", 320, 620)}{stamp_box("st3", 96, 940)}
    <div id="w-masla" class="pressed" lang="ur" dir="rtl" style="filter:url(#rough)"></div>
    <div id="w-hal" class="pressed" lang="ur" dir="rtl" style="filter:url(#rough)"></div>
    <div id="w-bizness" class="pressed" lang="ur" dir="rtl" style="filter:url(#rough)"></div>
    {cap("l1", "a problem", 538, 52, PLUM, 544)}
    {cap("l2", "its solution", 858, 52, PLUM, 320)}
    {cap("l3", "a whole business", 1178, 52, PLUM, 96)}
    <svg id="ln1" class="print" width="1080" height="1920" style="left:0;top:0">
      <path d="M540 430 Q430 440 470 612" fill="none" stroke="{PLUM}" stroke-width="5" stroke-dasharray="12 12" stroke-linecap="round"/></svg>
    <svg id="ln2" class="print" width="1080" height="1920" style="left:0;top:0">
      <path d="M316 750 Q206 760 246 932" fill="none" stroke="{PLUM}" stroke-width="5" stroke-dasharray="12 12" stroke-linecap="round"/></svg>
"""
script = """
        const st = [["#st1", "masla", "#l1"], ["#st2", "hal", "#l2"], ["#st3", "bizness", "#l3"]];
        st.forEach(([box, id, lab]) => {
          const p = byId(id);
          M.press(tl, $(box), L(p.t)); pressWord(id, $("#w-" + id)); M.print(tl, $(lab), L(p.t) + 4 * M.F, false, 10);
        });
        M.print(tl, $("#ln1"), L(8.64), false, 10);
        M.print(tl, $("#ln2"), L(9.71), false, 10);
        M.leave(tl, ["#st1", "#st2", "#st3", "#l1", "#l2", "#l3", "#ln1", "#ln2"].map($), L(11.42));
"""
scenes.append(("stamps", S, D, "multiply", body, script))

# ------------------------------------------------------------------ 4 problem: the street (v1 world, printed on oat)
S, D = 11.40, 3.80
px = "pr"
pile = [("bag", 540, 1270, 190, -8), ("bottle", 712, 1230, 96, 30), ("bagm", 650, 1300, 210, 6),
        ("bottle", 830, 1282, 96, -24), ("bottle", 590, 1205, 92, -60), ("bag", 770, 1186, 170, 12),
        ("bottle", 700, 1128, 96, 80), ("bagm", 860, 1330, 160, -10)]
sp = "".join(use(px, s, x, y, w, r) for s, x, y, w, r in pile)
bricks = "".join(f'<path d="M0 {y} L1080 {y}" stroke="{PLUM}" stroke-width="4" opacity=".5"/>' for y in range(900, 1400, 70))
bricks += "".join(f'<path d="M{x + (35 if (j % 2) else 0)} {900 + j*70} L{x + (35 if (j % 2) else 0)} {970 + j*70}" stroke="{PLUM}" stroke-width="4" opacity=".5"/>'
                  for j in range(7) for x in range(70, 1080, 140))
body = f"""
    {cap("p1", "Identify an", 300, 80, PLUM)}
    {cap("p2", "environmental", 392, 80, PLUM)}
    <div id="w-problem" class="pressed"></div>
    {cap("p3", "in your area", 724, 64, PLUM)}
    <svg id="street" class="print" width="1080" height="1920" viewBox="0 0 1080 1920" style="left:0;top:0">
      {defs(px).replace(ORANGE, MAG)}
      <rect x="-20" y="860" width="1120" height="540" fill="{MAG}" stroke="{PLUM}" stroke-width="6"/>
      {bricks}
      <rect x="-20" y="840" width="1120" height="40" fill="{PLUM}"/>
      <rect x="-20" y="1400" width="1120" height="560" fill="{PLUM}"/>
      <rect x="-20" y="1540" width="1120" height="96" fill="{CREAM}" stroke="{PLUM}" stroke-width="6"/>
      <path d="M40 1588 Q100 1572 160 1588 T280 1588 M600 1588 Q660 1572 720 1588 T840 1588" fill="none" stroke="{MAG}" stroke-width="6" stroke-linecap="round"/>
      {use(px, "bagm", 380, 1548, 120, 14)}
      {sp}
      <g transform="translate(60 830)">{person(px, "stand", arm_id="pr-arm", head_id="pr-head")}</g>
      <g id="pinw" transform="translate(650 1000)"><g id="pin"><path d="M60 0 Q118 0 118 58 Q118 100 60 160 Q2 100 2 58 Q2 0 60 0 Z" fill="{MAG}" stroke="{PLUM}" stroke-width="6"/><circle cx="60" cy="58" r="22" fill="{CREAM}" stroke="{PLUM}" stroke-width="6"/></g></g>
    </svg>
"""
script = """
        M.printDown(tl, $("#street"), L(11.50), 16);
        tl.set($("#pin"), { opacity: 0 }, 0);
        M.print(tl, $("#p1"), L(12.75));
        M.print(tl, $("#p2"), L(13.41));
        pressWord("problem", $("#w-problem"));
        tl.fromTo($("#pr-arm"), { rotation: 0, svgOrigin: "212 228" }, { rotation: -64, svgOrigin: "212 228", duration: 9 * M.F, ease: M.entrance }, L(13.69));
        tl.fromTo($("#pr-head"), { rotation: 0, svgOrigin: "160 180" }, { rotation: 7, svgOrigin: "160 180", duration: 8 * M.F, ease: M.entrance }, L(13.60));
        M.print(tl, $("#p3"), L(14.49));
        tl.set($("#pin"), { opacity: 1 }, L(14.49));
        tl.fromTo($("#pin"), { scale: 1.08, svgOrigin: "60 160" }, { scale: 1, svgOrigin: "60 160", duration: 3 * M.F, ease: M.entrance }, L(14.49));
        M.leave(tl, ["#p1", "#p2", "#p3", "#street"].map($), L(15.10));
"""
scenes.append(("problem", S, D, "multiply", body, script))

# ------------------------------------------------------------------ 5 solution: a newspaper becomes a lifafa
S, D = 15.20, 1.95
px = "so"
body = f"""
    {cap("s1", "Find a", 392, 80, PLUM)}
    <div id="w-solution" class="pressed"></div>
    <svg id="table" class="print" width="1080" height="1920" viewBox="0 0 1080 1920" style="left:0;top:0">
      <g transform="translate(600 640)">{person(px, "table", arm_id="so-arm", head_id="so-head")}</g>
      <rect x="-20" y="1160" width="1120" height="70" fill="{MAG}" stroke="{PLUM}" stroke-width="6"/>
      <rect x="-20" y="1230" width="1120" height="700" fill="{PLUM}"/>
    </svg>
    <div id="sheet" class="print" style="left:150px;top:960px;width:380px;height:210px;perspective:1400px">
      <div id="sheetTop" style="position:absolute;left:0;top:0;width:380px;height:105px;background:{NEWS};outline:5px solid {PLUM};transform-origin:50% 100%">
        <svg width="380" height="105">{newsprint_lines(20, 18, 340, 80, gap=22, cols=2, seed=3)}</svg></div>
      <div style="position:absolute;left:0;top:105px;width:380px;height:105px;background:{NEWS};outline:5px solid {PLUM}">
        <svg width="380" height="105">{newsprint_lines(20, 12, 340, 80, gap=22, cols=2, seed=4)}</svg></div>
    </div>
    <svg id="bagS" width="1080" height="1920" style="position:absolute;left:0;top:0;opacity:0">{news_bag("s", 230, 880, 230)}</svg>
"""
script = """
        M.printDown(tl, $("#table"), L(15.22), 12);
        M.printDown(tl, $("#sheet"), L(15.30), 10);
        M.print(tl, $("#s1"), L(15.82));
        pressWord("solution", $("#w-solution"));
        tl.fromTo($("#sheetTop"), { rotationX: 0 }, { rotationX: -175, duration: 7 * M.F, ease: M.move }, L(16.01));
        tl.set($("#sheet"), { opacity: 0 }, L(16.01) + 8 * M.F);
        tl.set($("#bagS"), { opacity: 1 }, L(16.01) + 8 * M.F);
        tl.fromTo($("#bagS"), { scale: 1.04, transformOrigin: "345px 1150px" }, { scale: 1, duration: 3 * M.F, ease: M.entrance }, L(16.01) + 8 * M.F);
        tl.fromTo($("#so-head"), { rotation: 0, svgOrigin: "160 180" }, { rotation: -8, svgOrigin: "160 180", duration: 8 * M.F, ease: M.entrance }, L(15.40));
        M.leave(tl, ["#s1", "#table", "#bagS"].map($), L(17.08));
"""
scenes.append(("solution", S, D, "multiply", body, script))

# ------------------------------------------------------------------ 6 business: the shop counter
S, D = 17.15, 2.85
px = "bu"
stripes = "".join(f'<rect x="{x}" y="820" width="90" height="120" fill="{MAG if (i % 2 == 0) else CREAM}" stroke="{PLUM}" stroke-width="5"/>'
                  f'<path d="M{x} 940 Q{x + 45} 990 {x + 90} 940" fill="{MAG if (i % 2 == 0) else CREAM}" stroke="{PLUM}" stroke-width="5"/>'
                  for i, x in enumerate(range(-30, 1100, 90)))
shelves = "".join(f'<rect x="440" y="{y}" width="600" height="14" fill="{PLUM}"/>' for y in (1040, 1130))
jars = "".join(f'<rect x="{x}" y="{y - 60}" width="48" height="60" rx="8" fill="{CREAM}" stroke="{PLUM}" stroke-width="5"/>'
               for y in (1040, 1130) for x in range(470, 1020, 90))
body = f"""
    {cap("u1", "Turn it into", 300, 80, PLUM)}
    {cap("u2", "a profitable", 392, 80, PLUM)}
    <div id="w-business" class="pressed"></div>
    <svg id="shop" class="print" width="1080" height="1920" viewBox="0 0 1080 1920" style="left:0;top:0">
      {defs(px)}
      <rect x="400" y="940" width="700" height="320" fill="{NEWS}" stroke="{PLUM}" stroke-width="6" opacity=".9"/>
      {shelves}{jars}
      {stripes}
      <g transform="translate(40 860)">{person(px, "stand", arm_id="bu-arm", head_id="bu-head")}</g>
      <rect x="380" y="1240" width="720" height="60" fill="{MAG}" stroke="{PLUM}" stroke-width="6"/>
      <rect x="400" y="1300" width="700" height="640" fill="{PLUM}"/>
    </svg>
    <svg id="bundle" width="1080" height="1920" style="position:absolute;left:0;top:0;opacity:0">
      {news_bag("b1", 470, 1080, 150)}{news_bag("b2", 520, 1070, 150)}{news_bag("b3", 570, 1060, 150)}
    </svg>
    <svg id="coinsB" width="1080" height="1920" style="position:absolute;left:0;top:0">
      {coin("k1", 820, 1206, 30)}{coin("k2", 880, 1214, 30)}{coin("k3", 850, 1190, 30)}
    </svg>
"""
script = """
        M.printDown(tl, $("#shop"), L(17.18), 14);
        M.print(tl, $("#u1"), L(17.99));
        tl.set($("#bundle"), { opacity: 1 }, L(17.99));
        tl.fromTo($("#bundle"), { x: -260 }, { x: 0, duration: 12 * M.F, ease: M.move }, L(17.99));
        tl.fromTo($("#bu-arm"), { rotation: 0, svgOrigin: "212 228" }, { rotation: -48, svgOrigin: "212 228", duration: 12 * M.F, ease: M.move }, L(17.99));
        M.print(tl, $("#u2"), L(19.19));
        ["#k1", "#k2", "#k3"].forEach((c, i) => {
          tl.fromTo($(c), { y: -700, opacity: 1 }, { y: 0, duration: 8 * M.F, ease: "power2.in" }, L(18.92) + M.stagger(i, 2, 9));
        });
        tl.set(["#k1", "#k2", "#k3"].map($), { opacity: 0 }, 0);
        pressWord("business", $("#w-business"));
        M.leave(tl, ["#u1", "#u2", "#shop", "#bundle", "#coinsB"].map($), L(19.92));
"""
scenes.append(("business", S, D, "multiply", body, script))

# ------------------------------------------------------------------ 7 practical examples, real-life scenarios
S, D = 19.95, 3.45
body = f"""
    {cap("x1", "Practical examples", 300, 84, PLUM)}
    {cap("x2", "Real-life scenarios", 300, 84, PLUM)}
    <div id="ph2" class="photo" style="left:96px;top:420px;width:700px;height:500px;transform:rotate(-2deg)">
      <video id="v-prac" class="clip" src="assets/footage/train-practical.mp4" muted playsinline data-start="0.40" data-duration="3.05" data-media-start="0"></video></div>
    <div id="ph3" class="photo" style="left:180px;top:720px;width:700px;height:500px;transform:rotate(1.6deg)">
      <video id="v-real" class="clip" src="assets/footage/train-real.mp4" muted playsinline data-start="1.95" data-duration="1.50" data-media-start="0.3"></video></div>
"""
script = """
        tl.set($("#ph2"), { opacity: 1 }, L(20.35)); M.printDown(tl, $("#ph2"), L(20.35), 16);
        M.print(tl, $("#x1"), L(20.53));
        M.leave(tl, $("#x1"), L(22.00), 3);
        tl.set($("#ph3"), { opacity: 1 }, L(21.90)); M.printDown(tl, $("#ph3"), L(21.90), 16);
        M.print(tl, $("#x2"), L(22.11));
        M.leave(tl, ["#x2", "#ph2", "#ph3"].map($), L(23.30));
"""
scenes.append(("practical", S, D, "multiply", body, script))

# ------------------------------------------------------------------ 8 roadmap: the stamps on the bag
S, D = 23.40, 3.90
def mini_stamp(id_, x, y, word, w=230, h=120):
    return (f'<g id="{id_}" style="opacity:0"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="none" stroke="{MAG}" stroke-width="7" filter="url(#rough)"/>'
            f'<text x="{x + w / 2}" y="{y + h * 0.66}" text-anchor="middle" direction="rtl" font-family="Noto Nastaliq Urdu" font-weight="700" font-size="58" fill="{MAG}" filter="url(#rough)">{word}</text></g>')
body = f"""
    {ROUGH}
    {cap("r1", "A roadmap", 300, 84, PLUM)}
    {cap("r2", "to your own green business", 392, 60, PLUM)}
    <svg id="bigbag" width="1080" height="1920" style="position:absolute;left:0;top:0;opacity:0">
      {news_bag("r", 230, 520, 560)}
      <path id="route" d="M640 790 C 620 860, 480 830, 465 925 S 600 1010, 620 1060" fill="none" stroke="{PLUM}" stroke-width="6" stroke-dasharray="14 12" stroke-linecap="round"/>
      {mini_stamp("m1", 520, 700, "مسئلہ")}{mini_stamp("m2", 330, 865, "حل")}{mini_stamp("m3", 520, 1030, "بزنس")}
    </svg>
"""
script = """
        tl.set($("#bigbag"), { opacity: 1 }, L(23.50)); M.printDown(tl, $("#bigbag"), L(23.50), 14);
        tl.set($("#route"), { opacity: 0 }, 0);
        [["#m1", 23.92], ["#m2", 24.66], ["#m3", 25.31]].forEach(([m, t]) => M.press(tl, $(m), L(t)));
        tl.set($("#route"), { opacity: 1 }, L(24.66));
        M.print(tl, $("#route"), L(24.66), false, 18);
        M.print(tl, $("#r1"), L(24.31));
        M.print(tl, $("#r2"), L(26.07));
        M.leave(tl, ["#r1", "#r2", "#bigbag"].map($), L(27.22));
"""
scenes.append(("roadmap", S, D, "multiply", body, script))

# ------------------------------------------------------------------ 9 and the best part?
S, D = 27.55, 1.10
body = f"""
    {cap("q1", "And the", 640, 120)}
    {cap("q2", "best part?", 770, 150, extra="font-weight:800")}
"""
script = """
        M.print(tl, $("#q1"), L(27.67), false, 8);
        M.print(tl, $("#q2"), L(27.95), false, 10);
        M.leave(tl, ["#q1", "#q2"].map($), L(28.55), 3);
"""
scenes.append(("best", S, D, "normal", body, script))

# ------------------------------------------------------------------ 10 on the Digital Youth Hub
S, D = 28.65, 2.40
body = f"""
    {cap("h1", "Available on the", 300, 72)}
    {cap("h2", "Digital Youth Hub", 384, 96, extra="font-weight:800")}
    <div id="ph4" class="photo" style="left:96px;top:540px;width:784px;height:366px;transform:rotate(-1.2deg);padding:10px">
      <video id="v-hub" class="clip" src="assets/footage/hub.mp4" muted playsinline data-start="0.10" data-duration="2.30" data-media-start="0"></video></div>
    <div id="ph5" class="photo" style="left:470px;top:900px;width:410px;height:322px;transform:rotate(2deg);padding:8px">
      <img src="assets/footage/course-card.png" alt="Online Green Business Course card in the course catalogue"/></div>
"""
script = """
        M.print(tl, $("#h1"), L(28.83));
        tl.set($("#ph4"), { opacity: 1 }, L(28.75)); M.printDown(tl, $("#ph4"), L(28.75), 14);
        M.print(tl, $("#h2"), L(29.91));
        tl.set($("#ph5"), { opacity: 1 }, L(30.05)); M.printDown(tl, $("#ph5"), L(30.05), 10);
        M.leave(tl, ["#h1", "#h2", "#ph4", "#ph5"].map($), L(30.64), 2);
"""
scenes.append(("hub", S, D, "normal", body, script))

# ------------------------------------------------------------------ 11 completely FREE
S, D = 30.60, 1.30
body = f"""
    {cap("f1", "Completely", 690, 96)}
    <div id="w-free" class="pressed"></div>
"""
script = """
        M.print(tl, $("#f1"), L(30.71), false, 10);
        pressWord("free", $("#w-free"));
        M.leave(tl, $("#f1"), L(31.86), 1);
"""
scenes.append(("free", S, D, "normal", body, script))

# ------------------------------------------------------------------ 12 end card
S, D = 31.89, DUR - 31.89
logos = [("vso-standard.png", "VSO"), ("pmyp.png", "Prime Minister's Youth Programme"),
         ("ukid.png", "UK International Development"), ("bargad.png", "Bargad")]
logo_html = "".join(f'<img src="assets/logos/{f}" alt="{a}" style="height:{h}px;width:auto;display:block"/>'
                    for (f, a), h in zip(logos, (104, 128, 120, 112)))
body = f"""
    <div id="w-signup" class="pressed"></div>
    {cap("e1", "today", 590, 110, extra="font-weight:800")}
    <div id="url" class="cap url" style="top:745px;left:96px;font-size:76px;color:{CREAM};font-family:'Space Mono',monospace;letter-spacing:0">pmyp.gov.pk</div>
    <div id="logos" class="print" style="left:96px;top:872px;width:784px;height:368px;background:#FFFFFF;border-radius:18px;
         display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;place-items:center;padding:22px 30px">{logo_html}</div>
"""
script = """
        pressWord("signup", $("#w-signup"));
        M.print(tl, $("#url"), L(33.16), false, 14);
        tl.set($("#logos"), { opacity: 1 }, L(33.60)); M.printDown(tl, $("#logos"), L(33.60), 14);
        M.print(tl, $("#e1"), L(34.55), false, 10);
        M.leave(tl, ["#e1", "#url", "#logos"].map($), L(36.55), 12);
"""
scenes.append(("end", S, D, "normal", body, script))

# ------------------------------------------------------------------ write scenes and root
os.makedirs(f"{OUT}/compositions", exist_ok=True)
for name in os.listdir(f"{OUT}/compositions"):
    if name.endswith(".html") and name not in ("bg.html",):
        os.remove(f"{OUT}/compositions/{name}")
for cid, s, d, blend, body, script in scenes:
    open(f"{OUT}/compositions/{cid}.html", "w").write(scene(cid, s, d, "", body, script))

hosts = "\n".join(
    f'      <div id="{cid}" class="plane" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{s:.2f}" '
    f'data-duration="{d:.2f}" data-track-index="{1 + i % 2}" data-track-kind="graphics" data-width="1080" data-height="1920" '
    f'style="z-index:{10 + i}{";mix-blend-mode:multiply" if blend == "multiply" else ""}"></div>'
    for i, (cid, s, d, blend, body, script) in enumerate(scenes))

root = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <link rel="stylesheet" href="assets/type.css" />
    <script>window.REEL_OFFSET = 0;</script>
    <script src="assets/data/vo-env.js"></script>
    <script src="assets/data/beats.js"></script>
    <script src="assets/motion.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #5D164D; }}
      #grain {{ position: absolute; inset: 0; background-image: url("assets/tex/grain-512.png"); background-size: 512px 512px;
               mix-blend-mode: soft-light; opacity: 0.22; pointer-events: none; z-index: 50; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.2f}" data-width="1080" data-height="1920">
      <div id="bg" data-composition-id="bg" data-composition-src="compositions/bg.html" data-start="0" data-duration="{DUR:.2f}"
           data-track-index="0" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:1"></div>
{hosts}
      <div id="grain" data-layout-ignore></div>
      <audio id="mix" class="clip" src="assets/audio/mix.wav" data-start="0" data-media-start="0" data-duration="{DUR:.2f}" data-track-index="5" data-volume="1"></audio>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
      const M = window.MOTION, KNOCK = {next(p["t"] for p in PRESSES if p["id"] == "free")};
      const planes = Array.from(document.querySelectorAll(".plane"));
      const bgHost = document.getElementById("bg");
      window.addEventListener("hf-seek", (e) => {{
        const t = e.detail.time;
        // Grain changes on twos: a seeded offset per pair of frames.
        const f = Math.round(t * 30), k = Math.floor(f / 2);
        document.getElementById("grain").style.backgroundPosition =
          `${{Math.floor(M.hash(k * 2 + 1) * 512)}}px ${{Math.floor(M.hash(k * 2 + 2) * 512)}}px`;
        // Everything printed sits on the sheet: it follows the camera drift at 0.3x.
        const cx = 1.6 * Math.sin(2 * Math.PI * 0.4 * t), cy = 1.2 * Math.sin(2 * Math.PI * 0.7 * t + 1.3);
        // FREE lands with a 4 px knock: down 4, back over three frames.
        const kf = f - Math.round(KNOCK * 30);
        const knock = kf >= 0 && kf < 4 ? [4, 3, 1.5, 0][kf] : 0;
        planes.forEach((p) => {{ p.style.transform = `translate(${{(-0.3 * cx).toFixed(3)}}px, ${{(-0.3 * cy + knock).toFixed(3)}}px)`; }});
        bgHost.style.transform = knock ? `translate(0px, ${{knock}}px)` : "";
      }});
    </script>
  </body>
</html>
"""
open(f"{OUT}/index.html", "w").write(root)
print("hook", HOOK, "scenes", [s[0] for s in scenes])
