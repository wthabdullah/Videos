"""Writes the Green Business reel: beats.js, every scene composition and index.html.

Times are reel seconds (voiceover file time minus 0.35 s). Word times come from the forced transcript
(see audio/transcript.md). Music: 142 BPM, a downbeat on 3.20, so beats fall on 3.20 + n * 0.4225.
Run:  python3 tools/build.py [--hook B] [--flat]
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from art import defs, use, person, M as MAG, O as ORANGE, P as PLUM, C as CREAM, SKIN

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = "B" if "--hook" in sys.argv and sys.argv[sys.argv.index("--hook") + 1] == "B" else "A"
FLAT = "--flat" in sys.argv          # comparison only: flat brand colour instead of paper
F = 1 / 30
DUR = 37.0
OAT_INK = PLUM
NEWS = "#ECE5D6"      # newsprint, matches assets/tex/newsprint.jpg
NEWS_IN = "#D6CCBA"   # the inside of a lifafa, in shade
MIX = "#F2BA89"       # orange tint, only for the coins and the Hook B overlap
NP_TEX = "assets/tex/newsprint.jpg"

# ------------------------------------------------------------------ timing (reel seconds)
# A Pull slides a new sheet over the old one. What was printed on the old sheet stays until the new sheet covers it.
PULLS = [{"t": 7.40, "frames": 14, "to": "oat", "out": "brand", "in": "stamps"},
         {"t": 27.28, "frames": 14, "to": "plum", "out": "board", "in": "best"}]
PULL_END = [round(p["t"] + p["frames"] * F, 4) for p in PULLS]
SHEETS = [{"t": 0, "sheet": "plum"}, {"t": PULL_END[0], "sheet": "oat"}, {"t": PULL_END[1], "sheet": "plum"}]

AR, UR = "Archivo GBC", "Noto Nastaliq Urdu"
def hero(id_, t, until, text, ink, baseline, color, depth=0.12, tex=None, out=4):
    return dict(id=id_, t=t, until=until, text=text, font=AR, weight=900, stretch="condensed", size=300, ink=ink,
                x=96, align="left", baseline=baseline, rtl=False, depth=depth, color=color, tex=tex, out=out)

PRESSES = [
    hero("one", 3.20, 3.92, "ONE", 440, 1236, ORANGE, 0.18, "ink-orange"),
    dict(id="soch", t=6.53, until=PULL_END[0], cut=True, text="سوچ", font=UR, weight=700, stretch="normal", size=190,
         axis=984, after=[{"text": "اسی", "size": 110}], gap=30, align="right", baseline=1200, rtl=True, depth=0.12,
         color=CREAM, tex="ink-cream"),
    hero("problem", 13.69, 15.10, "PROBLEM", 800, 700, OAT_INK, 0.07, "ink-plum"),
    hero("solution", 16.01, 17.08, "SOLUTION", 840, 700, OAT_INK, 0.07, "ink-plum"),
    hero("business", 19.49, 19.92, "BUSINESS", 840, 700, OAT_INK, 0.07, "ink-plum"),
    # FREE holds through "so" and the breath after it, and is cut one frame before SIGN UP lands: no empty plum frame before the CTA
    hero("free", 31.41, 32.46, "FREE", 760, 1110, ORANGE, 0.18, "ink-orange", out=1),
    hero("signup", 32.47, 36.55, "SIGN UP", 700, 560, ORANGE, 0.14, "ink-orange", out=8),
]
if HOOK == "B":
    PRESSES = [p for p in PRESSES if p["id"] != "one"]

beats = {"fps": 30, "hook": HOOK, "sheets": SHEETS, "pulls": PULLS, "presses": PRESSES}
open(f"{OUT}/assets/data/beats.js", "w").write(
    "/* Single source of timing, written by tools/build.py. Reel seconds = voiceover file seconds - 0.35. */\n"
    "window.BEATS = " + json.dumps(beats, ensure_ascii=False, indent=1) + ";\n")


# ------------------------------------------------------------------ scene wrapper
def scene(cid, start, dur, style, body, script):
    return f"""<template>
  <link rel="stylesheet" href="assets/type.css" />
  <style>
    #root {{ position: absolute; inset: 0; overflow: hidden; }}
    #root .cap {{ position: absolute; left: 96px; font-family: "Archivo GBC", sans-serif; font-weight: 700; font-stretch: 100%;
      letter-spacing: -0.01em; line-height: 1.0; white-space: nowrap; opacity: 0; }}
    #root .urp {{ position: absolute; font-family: "Noto Nastaliq Urdu", serif; font-weight: 700; white-space: nowrap; opacity: 0; }}
    #root .pressed {{ opacity: 0; }}
    #root .print {{ position: absolute; opacity: 0; }}
    #root .photo {{ position: absolute; background: #F6F1E9; padding: 14px; opacity: 0;
      box-shadow: 0 1px 0 rgba(30,5,25,.30), 0 10px 26px rgba(20,3,16,.34); }}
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
        M.placePress(el, p); M.press(tl, el, L(p.t));
        if (!p.cut) M.leave(tl, el, L(p.until), p.out || 4);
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


def newsprint_lines(x, y, w, h, gap=26, col=PLUM, op=0.22, cols=3, seed=1, th=9):
    """Grey 'text' lines in columns, deterministic ragged ends."""
    out, cw = [], (w - (cols - 1) * 24) / cols
    for c in range(cols):
        cx = x + c * (cw + 24)
        for i in range(int(h // gap)):
            k = (seed * 97 + c * 31 + i * 17) % 23
            ww = cw * (0.62 + 0.38 * (k / 22)) if (i % 7) != 6 else cw * 0.4
            out.append(f'<rect x="{cx + cw - ww:.0f}" y="{y + i * gap:.0f}" width="{ww:.0f}" height="{th}" rx="2" fill="{col}" opacity="{op}"/>')
    return "".join(out)


def news_bg(x=0, y=0):
    """CSS for a piece of newsprint whose texture stays continuous across the pieces of one sheet."""
    return f"background:{NEWS} url({NP_TEX}) {-x}px {-y}px/512px 512px"


def coin(id_, x, y, r=34):
    idattr = f' id="{id_}"' if id_ else ""
    return (f'<g{idattr}><g transform="translate({x} {y})"><circle r="{r}" fill="{MIX}" stroke="{PLUM}" stroke-width="6"/>'
            f'<circle r="{r - 12}" fill="none" stroke="{PLUM}" stroke-width="4" opacity=".55"/></g></g>')


def news_bag(px, x, y, w, id_="", shadow=True):
    """A lifafa: a flat bag folded and glued from an old newspaper, open at the top with a thumb notch.
    viewBox 0 0 300 360."""
    h = w * 360 / 300
    idattr = f' id="{id_}"' if id_ else ""
    pid, cid, bid = f"{px}-npx", f"{px}-bagc", f"{px}-blur"
    front = "M40 46 L114 46 A36 30 0 0 0 186 46 L260 46 L268 338 Q150 349 32 338 Z"
    lines = newsprint_lines(54, 106, 196, 196, gap=15, cols=2, seed=len(px) * 7 + 3, op=0.26, th=6)
    shade = (f'<filter id="{bid}" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="7"/></filter>'
             f'<ellipse cx="150" cy="342" rx="138" ry="13" fill="#1E0619" opacity=".38" filter="url(#{bid})"/>') if shadow else ""
    return f"""<g{idattr}><svg x="{x}" y="{y}" width="{w}" height="{h:.0f}" viewBox="0 0 300 360" overflow="visible">
      <defs><pattern id="{pid}" patternUnits="userSpaceOnUse" width="600" height="600"><image href="{NP_TEX}" width="600" height="600"/></pattern>
        <clipPath id="{cid}"><path d="{front}"/></clipPath></defs>
      {shade}
      <path d="M44 36 L256 36 L262 80 L38 80 Z" fill="{NEWS_IN}" stroke="{PLUM}" stroke-width="7" stroke-linejoin="round"/>
      <path d="{front}" fill="url(#{pid})" stroke="{PLUM}" stroke-width="7" stroke-linejoin="round"/>
      <g clip-path="url(#{cid})">{lines}
        <rect x="54" y="84" width="150" height="11" rx="2" fill="{PLUM}" opacity=".5"/>
        <rect x="160" y="200" width="90" height="62" fill="{PLUM}" opacity=".15"/></g>
      <path d="M58 52 L52 330 M242 52 L248 330" stroke="{PLUM}" stroke-width="3" opacity=".32" fill="none"/>
      <path d="M40 64 L112 64 M188 64 L260 64" stroke="{PLUM}" stroke-width="3" opacity=".32" fill="none"/>
      <path d="M34 306 Q150 314 266 306" stroke="{PLUM}" stroke-width="3" opacity=".4" fill="none"/>
    </svg></g>"""


# A rubber stamp: ink on the surface, so no dent. Ragged edges and voids where the rubber missed.
STAMPINK = """<svg width="0" height="0" style="position:absolute"><defs>
  <filter id="stampink" x="-8%" y="-8%" width="116%" height="116%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" seed="7" result="n1"/>
    <feDisplacementMap in="SourceGraphic" in2="n1" scale="3.5" xChannelSelector="R" yChannelSelector="G" result="rough"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.03 0.045" numOctaves="3" seed="11" result="n2"/>
    <feColorMatrix in="n2" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -10 7.6" result="mask"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="1" seed="5" result="n3"/>
    <feColorMatrix in="n3" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -30 19.0" result="speck"/>
    <feComposite in="mask" in2="speck" operator="in" result="m2"/>
    <feComposite in="rough" in2="m2" operator="in" result="ink"/>
    <feComponentTransfer in="ink"><feFuncA type="linear" slope="0.92"/></feComponentTransfer>
  </filter></defs></svg>"""


def seal(id_, cx, cy, n, rot, r=36, col=PLUM):
    """A round rubber stamp with a step number, centred on (cx, cy). The paper disc sits outside the ink filter,
    so the filter's voids show paper, not the busy panel art beneath (seal 3 sits on the awning stripes)."""
    c, size = r + 8, 2 * r + 16
    return (f'<svg id="{id_}" class="print" data-rot="{rot}" style="left:{cx - c}px;top:{cy - c}px;overflow:visible" width="{size}" height="{size}" viewBox="0 0 {size} {size}">'
            f'<circle cx="{c}" cy="{c}" r="{r + 1}" fill="{CREAM}"/>'
            f'<g filter="url(#stampink)"><circle cx="{c}" cy="{c}" r="{r}" fill="none" stroke="{col}" stroke-width="7"/>'
            f'<circle cx="{c}" cy="{c}" r="{r - 10}" fill="none" stroke="{col}" stroke-width="2.5"/>'
            f'<text x="{c}" y="{c + 17}" text-anchor="middle" font-family="Archivo GBC" font-weight="900" font-size="50" '
            f'style="font-stretch:75%" fill="{col}">{n}</text></g></svg>')


def stamp(id_, x, y, w, h, word, size, rot, col=MAG):
    sw = max(6, round(h * 0.045))
    return (f'<svg id="{id_}" class="print" data-rot="{rot}" style="left:{x}px;top:{y}px;overflow:visible" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<g filter="url(#stampink)">'
            f'<rect x="{sw / 2 + 1}" y="{sw / 2 + 1}" width="{w - sw - 2}" height="{h - sw - 2}" rx="{h * 0.1:.0f}" fill="none" stroke="{col}" stroke-width="{sw}"/>'
            f'<rect x="{h * 0.1:.0f}" y="{h * 0.1:.0f}" width="{w - h * 0.2:.0f}" height="{h * 0.8:.0f}" rx="{h * 0.05:.0f}" fill="none" stroke="{col}" stroke-width="{max(2, sw * 0.3):.0f}"/>'
            f'<text x="{w / 2}" y="{h * 0.69:.0f}" text-anchor="middle" direction="rtl" font-family="Noto Nastaliq Urdu" font-weight="700" font-size="{size}" fill="{col}">{word}</text>'
            f'</g></svg>')


# ------------------------------------------------------------------ the illustrated world, reused as comic panels
def street_art(px, arm_rot=0, head_rot=0, ids=True, pin=True):
    """The street: a wall, a heap of plastic, a nallah, and her. 1080 x 1920 space; the action is in y 830 to 1640."""
    pile = [("bag", 540, 1270, 190, -8), ("bottle", 712, 1230, 96, 30), ("bagm", 650, 1300, 210, 6),
            ("bottle", 830, 1282, 96, -24), ("bottle", 590, 1205, 92, -60), ("bag", 770, 1186, 170, 12),
            ("bottle", 700, 1128, 96, 80), ("bagm", 860, 1330, 160, -10)]
    sp = "".join(use(px, s, x, y, w, r) for s, x, y, w, r in pile)
    bricks = "".join(f'<path d="M0 {y} L1080 {y}" stroke="{PLUM}" stroke-width="4" opacity=".5"/>' for y in range(900, 1400, 70))
    bricks += "".join(f'<path d="M{x + (35 if (j % 2) else 0)} {900 + j*70} L{x + (35 if (j % 2) else 0)} {970 + j*70}" stroke="{PLUM}" stroke-width="4" opacity=".5"/>'
                      for j in range(7) for x in range(70, 1080, 140))
    a, hd = (f"{px}-arm", f"{px}-head") if ids else ("", "")
    pin_svg = (f'<g transform="translate(650 1000)"><g id="{px}-pin"><path d="M60 0 Q118 0 118 58 Q118 100 60 160 Q2 100 2 58 Q2 0 60 0 Z" '
               f'fill="{MAG}" stroke="{PLUM}" stroke-width="6"/><circle cx="60" cy="58" r="22" fill="{CREAM}" stroke="{PLUM}" stroke-width="6"/></g></g>') if pin else ""
    return f"""{defs(px).replace(ORANGE, MAG)}
      <rect x="-20" y="860" width="1120" height="540" fill="{MAG}" stroke="{PLUM}" stroke-width="6"/>
      {bricks}
      <rect x="-20" y="840" width="1120" height="40" fill="{PLUM}"/>
      <rect x="-20" y="1400" width="1120" height="560" fill="{PLUM}"/>
      <rect x="-20" y="1540" width="1120" height="96" fill="{CREAM}" stroke="{PLUM}" stroke-width="6"/>
      <path d="M40 1588 Q100 1572 160 1588 T280 1588 M600 1588 Q660 1572 720 1588 T840 1588" fill="none" stroke="{MAG}" stroke-width="6" stroke-linecap="round"/>
      {use(px, "bagm", 380, 1548, 120, 14)}
      {sp}
      <g transform="translate(60 830)">{person(px, "stand", arm_id=a, head_id=hd, arm_rot=arm_rot, head_rot=head_rot)}</g>
      {pin_svg}"""


# The table: she stands behind it, centred, and holds a sheet of newspaper upright on it.
TBL_X, TBL_Y, TBL_S, TABLE_TOP = 348, 678, 1.2, 1215
HANDS = [(TBL_X + 93 * TBL_S, TBL_Y + 446 * TBL_S), (TBL_X + 236 * TBL_S, TBL_Y + 438 * TBL_S)]


def hands_svg():
    return "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{17 * TBL_S:.1f}" fill="{SKIN}" stroke="{PLUM}" stroke-width="{6 * TBL_S:.1f}"/>' for x, y in HANDS)


def paper_stack():
    out = []
    for x, y, w in [(704, 1189, 196), (712, 1171, 186), (700, 1153, 200)]:
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="20" rx="2" fill="{NEWS}" stroke="{PLUM}" stroke-width="5"/>'
                   f'<rect x="{x + 14}" y="{y + 8}" width="{w * 0.55:.0f}" height="4" fill="{PLUM}" opacity=".3"/>')
    return "".join(out)


def table_art(px, ids=True, bag=False, head_rot=0):
    a, hd = (f"{px}-arm", f"{px}-head") if ids else ("", "")
    return f"""
      <g transform="translate({TBL_X} {TBL_Y}) scale({TBL_S})">{person(px, "table", arm_id=a, head_id=hd, head_rot=head_rot)}</g>
      {paper_stack()}
      <rect x="-20" y="{TABLE_TOP}" width="1120" height="60" fill="{MAG}" stroke="{PLUM}" stroke-width="6"/>
      <rect x="-20" y="{TABLE_TOP + 60}" width="1120" height="700" fill="{PLUM}"/>
      {news_bag(px, 445, 975, 200, shadow=False) if bag else ""}
      {hands_svg() if bag else ""}"""


def shop_art(px, arm_rot=0, ids=True, goods=False):
    stripes = "".join(f'<rect x="{x}" y="820" width="90" height="120" fill="{MAG if (i % 2 == 0) else CREAM}" stroke="{PLUM}" stroke-width="5"/>'
                      f'<path d="M{x} 940 Q{x + 45} 990 {x + 90} 940" fill="{MAG if (i % 2 == 0) else CREAM}" stroke="{PLUM}" stroke-width="5"/>'
                      for i, x in enumerate(range(-30, 1100, 90)))
    shelves = "".join(f'<rect x="440" y="{y}" width="600" height="14" fill="{PLUM}"/>' for y in (1040, 1130))
    jars = "".join(f'<rect x="{x}" y="{y - 60}" width="48" height="60" rx="8" fill="{CREAM}" stroke="{PLUM}" stroke-width="5"/>'
                   for y in (1040, 1130) for x in range(470, 1020, 90))
    a, hd = (f"{px}-arm", f"{px}-head") if ids else ("", "")
    extra = ""
    if goods:
        extra = (news_bag(px + "1", 470, 1080, 150, shadow=False) + news_bag(px + "2", 520, 1070, 150, shadow=False)
                 + news_bag(px + "3", 570, 1060, 150, shadow=False) + coin("", 820, 1206, 30) + coin("", 880, 1214, 30) + coin("", 850, 1190, 30))
    return f"""{defs(px)}
      <rect x="400" y="940" width="700" height="320" fill="{NEWS}" stroke="{PLUM}" stroke-width="6" opacity=".9"/>
      {shelves}{jars}
      {stripes}
      <g transform="translate(40 860)">{person(px, "stand", arm_id=a, head_id=hd, arm_rot=arm_rot)}</g>
      {extra}
      <rect x="380" y="1240" width="720" height="60" fill="{MAG}" stroke="{PLUM}" stroke-width="6"/>
      <rect x="400" y="1300" width="700" height="640" fill="{PLUM}"/>"""


scenes = []   # (cid, start, dur, blend, html)

# ------------------------------------------------------------------ 1 hook A: newspaper, two folds, lifafa, coins, ONE
if HOOK == "A":
    S, D = 0.0, 3.95
    top_lines = newsprint_lines(40, 400, 808, 30, cols=3, seed=2)
    body = f"""
    {urp("kis", "کس نے کہا", 984, 300, 92)}
    <div id="npShadow" style="position:absolute;left:96px;top:300px;width:888px;height:880px;box-shadow:0 2px 0 rgba(20,3,16,.35),0 16px 34px rgba(20,3,16,.42)"></div>
    <div id="np" style="position:absolute;left:96px;top:300px;width:888px;height:880px;perspective:2400px">
      <div id="npBot" style="position:absolute;left:0;top:440px;width:888px;height:440px;transform-style:preserve-3d">
        <div id="npBL" style="position:absolute;left:0;top:0;width:444px;height:440px;transform-origin:100% 50%;transform-style:preserve-3d">
          <div style="position:absolute;inset:0;{news_bg(0, 440)};backface-visibility:hidden;overflow:hidden">
            <svg id="blA" width="444" height="440" style="position:absolute;left:0;top:0">{newsprint_lines(30, 30, 384, 380, cols=2, seed=5)}</svg>
            <svg id="blB" width="888" height="440" style="position:absolute;left:0;top:0;opacity:0">{newsprint_lines(40, 30, 808, 380, cols=3, seed=13, op=.12)}</svg>
            <div id="shBLf" style="position:absolute;inset:0;background:#1E0619;opacity:0"></div></div>
          <div style="position:absolute;inset:0;{news_bg(444, 440)};transform:rotateY(180deg);backface-visibility:hidden">
            <svg width="444" height="440">{newsprint_lines(30, 30, 384, 380, cols=2, seed=9, op=.12)}</svg>
            <div id="shBLb" style="position:absolute;inset:0;background:#1E0619;opacity:0"></div></div>
        </div>
        <div id="npBR" style="position:absolute;left:444px;top:0;width:444px;height:440px;{news_bg(444, 440)};overflow:hidden">
          <svg id="brA" width="444" height="440" style="position:absolute;left:0;top:0">{newsprint_lines(30, 30, 384, 380, cols=2, seed=6)}<rect x="30" y="250" width="384" height="160" fill="{PLUM}" opacity=".16"/></svg>
          <svg id="brB" width="888" height="440" style="position:absolute;left:-444px;top:0;opacity:0">{newsprint_lines(40, 30, 808, 380, cols=3, seed=13, op=.12)}</svg>
        </div>
        <div id="npCrease" style="position:absolute;left:0;top:-3px;width:888px;height:6px;background:linear-gradient(#0000,rgba(93,22,77,.25),#0000);opacity:0"></div>
      </div>
      <div id="npTop" style="position:absolute;left:0;top:0;width:888px;height:440px;transform-origin:50% 100%;transform-style:preserve-3d">
        <div style="position:absolute;inset:0;{news_bg(0, 0)};backface-visibility:hidden">
          <svg width="888" height="440" style="position:absolute;left:0;top:0">
            <rect x="40" y="28" width="808" height="10" fill="{PLUM}"/><rect x="40" y="46" width="808" height="3" fill="{PLUM}"/>
            {top_lines}
          </svg>
          <div id="hl1" class="urp" lang="ur" dir="rtl" style="right:44px;top:24px;font-size:100px;line-height:170px;color:{PLUM}">پیسہ کمانا یا</div>
          <div id="hl2" class="urp" lang="ur" dir="rtl" style="right:44px;top:236px;font-size:100px;line-height:170px;color:{PLUM}">پلینیٹ کو بچانا؟</div>
          <div id="shTf" style="position:absolute;inset:0;background:#1E0619;opacity:0"></div>
        </div>
        <div style="position:absolute;inset:0;{news_bg(0, 0)};transform:rotateX(180deg);backface-visibility:hidden">
          <svg width="888" height="440">{newsprint_lines(40, 30, 808, 380, cols=3, seed=13, op=.12)}</svg>
          <div id="shTb" style="position:absolute;inset:0;background:#1E0619;opacity:0"></div></div>
      </div>
    </div>
    <svg id="bagScene" width="1080" height="1920" style="position:absolute;left:0;top:0;opacity:0">
      {coin("c1", 700, 900)}{coin("c2", 790, 900)}{coin("c3", 745, 900)}
      {news_bag("h", 552, 700, 392, "bag")}
    </svg>
    {cap("pick", "You have to pick only", 520, 76)}
    <div id="w-one" class="pressed"></div>
"""
    script = f"""
        M.print(tl, $("#hl1"), L(0.12), true, 12);
        M.print(tl, $("#hl2"), L(0.86), true, 12);
        tl.set($("#np"), {{ opacity: 1 }}, 0);
        // fold one: the top half comes down over the bottom (kis, 1.71). It darkens as it turns away from the light;
        // the headline is printed on that face, so it turns with the page and is gone once the face does.
        tl.fromTo($("#npTop"), {{ rotationX: 0 }}, {{ rotationX: -180, duration: 8 * M.F, ease: M.move }}, L(1.71));
        tl.fromTo($("#shTf"), {{ opacity: 0 }}, {{ opacity: 0.32, duration: 4 * M.F, ease: "none" }}, L(1.71));
        tl.fromTo($("#shTb"), {{ opacity: 0.32 }}, {{ opacity: 0, duration: 4 * M.F, ease: "none" }}, L(1.71) + 4 * M.F);
        // once down, the top half is swapped for flat stand-ins that show its back (no z-fighting in the fold)
        tl.set($("#npTop"), {{ opacity: 0 }}, L(1.71) + 8 * M.F);
        tl.set([$("#blA"), $("#brA")], {{ opacity: 0 }}, L(1.71) + 8 * M.F);
        tl.set([$("#blB"), $("#brB")], {{ opacity: 1 }}, L(1.71) + 8 * M.F);
        tl.fromTo($("#npCrease"), {{ opacity: 0 }}, {{ opacity: 1, duration: 2 * M.F }}, L(1.71) + 8 * M.F);
        tl.set($("#npShadow"), {{ top: 740, height: 440 }}, L(1.71));
        // fold two: the left half over the right (you, 2.31)
        tl.fromTo($("#npBL"), {{ rotationY: 0 }}, {{ rotationY: 180, duration: 8 * M.F, ease: M.move }}, L(2.31));
        tl.fromTo($("#shBLf"), {{ opacity: 0 }}, {{ opacity: 0.32, duration: 4 * M.F, ease: "none" }}, L(2.31));
        tl.fromTo($("#shBLb"), {{ opacity: 0.32 }}, {{ opacity: 0, duration: 4 * M.F, ease: "none" }}, L(2.31) + 4 * M.F);
        tl.set($("#npShadow"), {{ left: 540, width: 444 }}, L(2.31));
        // hard cut to the lifafa (pick, 2.69)
        tl.set([$("#np"), $("#npShadow")], {{ opacity: 0 }}, L(2.69));
        tl.set($("#bagScene"), {{ opacity: 1 }}, L(2.69));
        // coins drop into the bag (only, 2.89): gravity in, no bounce
        ["#c1", "#c2", "#c3"].forEach((c, i) => {{
          const t = L(2.89) + M.stagger(i, 2, 4);
          tl.fromTo($(c), {{ y: -250, opacity: 1 }}, {{ y: 0, duration: 7 * M.F, ease: "power2.in" }}, t);
        }});
        // kis sits under the paper and is uncovered as the top half folds away; two frames late so the
        // overhang of its first stroke never shows past the paper's corner before the fold starts
        M.print(tl, $("#kis"), L(1.71) + 2 * M.F, true, 10);
        M.print(tl, $("#pick"), L(2.31), false, 12);
        pressWord("one", $("#w-one"));
        M.leave(tl, [$("#bagScene"), $("#kis"), $("#pick")], L(3.92), 1);
"""
    scenes.append(("hook", S, D, "normal", body, script))
else:
    # Hook B: پیسہ in cream and پلینیٹ in orange, overlapping; the overlap is pressed in MIX on "one".
    S, D = 0.0, 3.95
    body = f"""
    <svg id="hb" data-layout-allow-overlap width="1080" height="1920" style="position:absolute;left:0;top:0">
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

# ------------------------------------------------------------------ 2 brand line, with the real course card
S, D = 3.95, PULL_END[0] - 3.95
body = f"""
    {cap("b1", "VSO and PMYP’s", 300, 84)}
    {cap("b2", "Green Business course", 392, 76)}
    <div id="ph1" class="photo" style="left:150px;top:500px;width:668px;height:528px;padding:14px">
      <img src="assets/footage/course-card@2x.png" alt="The Online Green Business Course card on the Digital Youth Hub, 55 minutes"/></div>
    <div id="u-isi" class="urp" lang="ur" dir="rtl"></div>
    <div id="u-se" class="urp" lang="ur" dir="rtl"></div>
    <div id="w-soch" class="pressed" lang="ur" dir="rtl"></div>
"""
script = f"""
        M.print(tl, $("#b1"), L(4.16));
        M.print(tl, $("#b2"), L(5.43));
        tl.set($("#ph1"), {{ rotation: -1.5 }}, 0);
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
        // nothing leaves: the oat sheet is pulled over all of it (7.40)
"""
scenes.append(("brand", S, D, "normal", body, script))

# ------------------------------------------------------------------ 3 three stamps (oat, multiply)
S, D = 7.55, 3.95
body = f"""
    {STAMPINK}
    {stamp("st1", 544, 322, 400, 220, "مسئلہ", 120, -4)}
    {stamp("st2", 320, 642, 400, 220, "حل", 132, 3)}
    {stamp("st3", 96, 962, 400, 220, "بزنس", 120, -2)}
    {cap("l1", "a problem", 560, 52, PLUM, 560)}
    {cap("l2", "its solution", 880, 52, PLUM, 336)}
    {cap("l3", "a whole business", 1196, 52, PLUM, 112)}
    <svg id="ln1" class="print" width="1080" height="1920" style="left:0;top:0">
      <path d="M540 452 Q430 462 470 634" fill="none" stroke="{PLUM}" stroke-width="5" stroke-dasharray="12 12" stroke-linecap="round"/></svg>
    <svg id="ln2" class="print" width="1080" height="1920" style="left:0;top:0">
      <path d="M316 772 Q206 782 246 954" fill="none" stroke="{PLUM}" stroke-width="5" stroke-dasharray="12 12" stroke-linecap="round"/></svg>
"""
script = """
        const st = [["#st1", 7.95, "#l1"], ["#st2", 8.91, "#l2"], ["#st3", 10.69, "#l3"]];
        st.forEach(([box, t, lab]) => {
          const el = $(box);
          tl.set(el, { rotation: +el.dataset.rot, transformOrigin: "50% 50%" }, 0);
          M.press(tl, el, L(t)); M.print(tl, $(lab), L(t) + 4 * M.F, false, 10);
        });
        M.print(tl, $("#ln1"), L(8.64), false, 10);
        M.print(tl, $("#ln2"), L(9.71), false, 10);
        M.leave(tl, ["#st1", "#st2", "#st3", "#l1", "#l2", "#l3", "#ln1", "#ln2"].map($), L(11.42));
"""
scenes.append(("stamps", S, D, "multiply", body, script))

# ------------------------------------------------------------------ 4 problem: the street (v1 world, printed on oat)
S, D = 11.40, 3.80
body = f"""
    {cap("p1", "Identify an", 300, 80, PLUM)}
    {cap("p2", "environmental", 392, 80, PLUM)}
    <div id="w-problem" class="pressed"></div>
    {cap("p3", "in your area", 724, 64, PLUM)}
    <svg id="street" class="print" width="1080" height="1920" viewBox="0 0 1080 1920" style="left:0;top:0">
      {street_art("pr")}
    </svg>
"""
script = """
        M.printDown(tl, $("#street"), L(11.50), 16);
        tl.set($("#pr-pin"), { opacity: 0 }, 0);
        M.print(tl, $("#p1"), L(12.75));
        M.print(tl, $("#p2"), L(13.41));
        pressWord("problem", $("#w-problem"));
        tl.fromTo($("#pr-arm"), { rotation: 0, svgOrigin: "212 228" }, { rotation: -64, svgOrigin: "212 228", duration: 9 * M.F, ease: M.entrance }, L(13.69));
        tl.fromTo($("#pr-head"), { rotation: 0, svgOrigin: "160 180" }, { rotation: 7, svgOrigin: "160 180", duration: 8 * M.F, ease: M.entrance }, L(13.60));
        M.print(tl, $("#p3"), L(14.49));
        tl.set($("#pr-pin"), { opacity: 1 }, L(14.49));
        tl.fromTo($("#pr-pin"), { scale: 1.08, svgOrigin: "60 160" }, { scale: 1, svgOrigin: "60 160", duration: 3 * M.F, ease: M.entrance }, L(14.49));
        M.leave(tl, ["#p1", "#p2", "#p3", "#street"].map($), L(15.10));
"""
scenes.append(("problem", S, D, "multiply", body, script))

# ------------------------------------------------------------------ 5 solution: she folds a newspaper into a lifafa
S, D = 15.20, 1.95
SH_X, SH_Y, SH_W, SH_H = 425, 1050, 240, 160
body = f"""
    {cap("s1", "Find a", 392, 80, PLUM)}
    <div id="w-solution" class="pressed"></div>
    <svg id="table" class="print" width="1080" height="1920" viewBox="0 0 1080 1920" style="left:0;top:0">
      {table_art("so")}
    </svg>
    <div id="sheet" class="print" style="left:{SH_X}px;top:{SH_Y}px;width:{SH_W}px;height:{SH_H}px;perspective:1400px">
      <div id="sheetTop" style="position:absolute;left:0;top:0;width:{SH_W}px;height:{SH_H // 2}px;{news_bg(0, 0)};outline:5px solid {PLUM};transform-origin:50% 100%">
        <svg width="{SH_W}" height="{SH_H // 2}">{newsprint_lines(14, 14, SH_W - 28, SH_H // 2 - 14, gap=16, cols=2, seed=3, th=6)}</svg></div>
      <div style="position:absolute;left:0;top:{SH_H // 2}px;width:{SH_W}px;height:{SH_H // 2}px;{news_bg(0, SH_H // 2)};outline:5px solid {PLUM}">
        <svg width="{SH_W}" height="{SH_H // 2}">{newsprint_lines(14, 8, SH_W - 28, SH_H // 2 - 14, gap=16, cols=2, seed=4, th=6)}</svg></div>
    </div>
    <svg id="bagS" width="1080" height="1920" style="position:absolute;left:0;top:0;opacity:0">{news_bag("s", 445, 975, 200, shadow=False)}</svg>
    <svg id="hands" width="1080" height="1920" style="position:absolute;left:0;top:0;opacity:0">{hands_svg()}</svg>
"""
script = """
        M.printDown(tl, $("#table"), L(15.22), 12);
        M.printDown(tl, $("#sheet"), L(15.30), 10);
        tl.set($("#hands"), { opacity: 1 }, L(15.30) + 4 * M.F);
        M.print(tl, $("#s1"), L(15.82));
        pressWord("solution", $("#w-solution"));
        tl.fromTo($("#sheetTop"), { rotationX: 0 }, { rotationX: -175, duration: 7 * M.F, ease: M.move }, L(16.01));
        tl.set($("#sheet"), { opacity: 0 }, L(16.01) + 8 * M.F);
        tl.set($("#bagS"), { opacity: 1 }, L(16.01) + 8 * M.F);
        tl.fromTo($("#bagS"), { scale: 1.04, transformOrigin: "545px 1200px" }, { scale: 1, duration: 3 * M.F, ease: M.entrance }, L(16.01) + 8 * M.F);
        tl.fromTo($("#so-head"), { rotation: 0, svgOrigin: "160 180" }, { rotation: -8, svgOrigin: "160 180", duration: 8 * M.F, ease: M.entrance }, L(15.40));
        M.leave(tl, ["#s1", "#table", "#bagS", "#hands"].map($), L(17.08));
"""
scenes.append(("solution", S, D, "multiply", body, script))

# ------------------------------------------------------------------ 6 business: the shop counter
S, D = 17.15, 2.85
body = f"""
    {cap("u1", "Turn it into", 300, 80, PLUM)}
    {cap("u2", "a profitable", 392, 80, PLUM)}
    <div id="w-business" class="pressed"></div>
    <svg id="shop" class="print" width="1080" height="1920" viewBox="0 0 1080 1920" style="left:0;top:0">
      {shop_art("bu")}
    </svg>
    <svg id="bundle" width="1080" height="1920" style="position:absolute;left:0;top:0;opacity:0">
      {news_bag("b1", 470, 1080, 150, shadow=False)}{news_bag("b2", 520, 1070, 150, shadow=False)}{news_bag("b3", 570, 1060, 150, shadow=False)}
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

# ------------------------------------------------------------------ 7 the board: her three scenes as comic panels, then the route
# Practical examples and real-life scenarios are her own three scenes, printed small. "A roadmap": a dashed route
# joins them and each is stamped with its step number, on the beat.
S, D = 19.95, PULL_END[1] - 19.95
PNW, PNH = 360, 270
PANELS = [  # id, x, y, art, viewBox crop, rotation, print time
    ("pn1", 96, 470, street_art("q1", arm_rot=-64, head_rot=7, ids=False), "0 805 1080 810", -1.2, 20.10),
    ("pn2", 520, 650, table_art("q2", ids=False, bag=True, head_rot=-8), "60 700 960 720", 1.0, 20.95),
    ("pn3", 96, 890, shop_art("q3", arm_rot=-48, ids=False, goods=True), "0 795 1080 810", -0.8, 21.79),
]
def panel(id_, x, y, art, vb, rot):
    return (f'<svg id="{id_}" class="print" data-rot="{rot}" width="{PNW}" height="{PNH}" viewBox="0 0 {PNW} {PNH}" style="left:{x}px;top:{y}px;overflow:visible">'
            f'<svg x="0" y="0" width="{PNW}" height="{PNH}" viewBox="{vb}" preserveAspectRatio="xMidYMid slice">{art}</svg>'
            f'<rect x="2.5" y="2.5" width="{PNW - 5}" height="{PNH - 5}" fill="none" stroke="{PLUM}" stroke-width="5"/></svg>')
ROUTE = "M462 560 C 560 556, 640 580, 640 642 M800 928 C 800 1010, 600 1034, 462 1030"
body = f"""
    {STAMPINK}
    {cap("x1", "Practical examples", 300, 84, PLUM)}
    {cap("x2", "Real-life scenarios", 300, 84, PLUM)}
    {cap("r1", "A roadmap to", 300, 84, PLUM)}
    {cap("r2", "your own green business", 392, 60, PLUM)}
    {"".join(panel(i, x, y, a, vb, r) for i, x, y, a, vb, r, t in PANELS)}
    <svg id="route" width="1080" height="1920" style="position:absolute;left:0;top:0">
      <defs><mask id="routeM" maskUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1920">
        <path id="routeReveal" d="{ROUTE}" fill="none" stroke="#fff" stroke-width="16" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/></mask></defs>
      <path d="{ROUTE}" fill="none" stroke="{PLUM}" stroke-width="6" stroke-dasharray="14 12" stroke-linecap="round" mask="url(#routeM)"/>
    </svg>
    {seal("bs1", 406, 520, 1, -8)}
    {seal("bs2", 830, 700, 2, 6)}
    {seal("bs3", 406, 940, 3, -4)}
"""
script = """
        const panels = [["#pn1", 20.10], ["#pn2", 20.95], ["#pn3", 21.79]];
        panels.forEach(([id, t]) => {
          const el = $(id);
          tl.set(el, { rotation: +el.dataset.rot, transformOrigin: "50% 50%" }, 0);
          M.printDown(tl, el, L(t), 12);
        });
        M.print(tl, $("#x1"), L(20.53));
        M.leave(tl, $("#x1"), L(22.00), 3);
        M.print(tl, $("#x2"), L(22.11));
        M.leave(tl, $("#x2"), L(23.40), 3);
        M.print(tl, $("#r1"), L(24.31));
        // the route draws itself from the first panel to the last, on the beat (24.33 to 25.17)
        tl.fromTo($("#routeReveal"), { attr: { "stroke-dashoffset": 1 } }, { attr: { "stroke-dashoffset": 0 }, duration: 25 * M.F, ease: M.move }, L(24.33));
        [["#bs1", 24.75], ["#bs2", 25.17], ["#bs3", 25.60]].forEach(([id, t]) => {
          const el = $(id);
          tl.set(el, { rotation: +el.dataset.rot, transformOrigin: "50% 50%" }, 0);
          M.press(tl, el, L(t));
        });
        M.print(tl, $("#r2"), L(25.57), false, 14);
        // nothing leaves: the plum sheet is pulled over the board (27.28)
"""
scenes.append(("board", S, D, "multiply", body, script))

# ------------------------------------------------------------------ 8 and the best part?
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

# ------------------------------------------------------------------ 9 on the Digital Youth Hub
S, D = 28.65, 2.40
body = f"""
    {cap("h1", "Available on the", 300, 72)}
    {cap("h2", "Digital Youth Hub", 384, 96, extra="font-weight:800")}
    <div id="ph4" class="photo" style="left:96px;top:540px;width:784px;height:366px;padding:10px">
      <video id="v-hub" class="clip" src="assets/footage/hub.mp4" muted playsinline data-start="0.10" data-duration="2.30" data-media-start="0"></video></div>
    <div id="ph5" class="photo" style="left:470px;top:900px;width:410px;height:322px;padding:8px">
      <img src="assets/footage/course-card@2x.png" alt="Online Green Business Course card in the course catalogue"/></div>
"""
script = """
        tl.set($("#ph4"), { rotation: -1.2 }, 0); tl.set($("#ph5"), { rotation: 2 }, 0);
        M.print(tl, $("#h1"), L(28.83));
        tl.set($("#ph4"), { opacity: 1 }, L(28.75)); M.printDown(tl, $("#ph4"), L(28.75), 14);
        M.print(tl, $("#h2"), L(29.91));
        tl.set($("#ph5"), { opacity: 1 }, L(30.05)); M.printDown(tl, $("#ph5"), L(30.05), 10);
        M.leave(tl, ["#h1", "#h2", "#ph4", "#ph5"].map($), L(30.64), 2);
"""
scenes.append(("hub", S, D, "normal", body, script))

# ------------------------------------------------------------------ 10 completely FREE
S, D = 30.60, 1.90
body = f"""
    {cap("f1", "Completely", 690, 96)}
    <div id="w-free" class="pressed"></div>
"""
script = """
        M.print(tl, $("#f1"), L(30.71), false, 10);
        pressWord("free", $("#w-free"));
        M.leave(tl, $("#f1"), L(32.46), 1);
"""
scenes.append(("free", S, D, "normal", body, script))

# ------------------------------------------------------------------ 11 end card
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
         box-shadow:0 1px 0 rgba(30,5,25,.30),0 10px 26px rgba(20,3,16,.34);
         display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;place-items:center;padding:22px 30px">{logo_html}</div>
"""
script = """
        pressWord("signup", $("#w-signup"));
        M.print(tl, $("#url"), L(33.16), false, 14);
        tl.set($("#logos"), { opacity: 1 }, L(33.60)); M.printDown(tl, $("#logos"), L(33.60), 14);
        M.print(tl, $("#e1"), L(34.55), false, 10);
        M.leave(tl, ["#e1", "#url", "#logos"].map($), L(36.55), 8);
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
    <script>window.REEL_OFFSET = 0;{"window.BG_FLAT = true;" if FLAT else ""}</script>
    <script src="assets/data/beats.js"></script>
    <script src="assets/motion.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #5D164D; }}
      #grain {{ position: absolute; inset: 0; background-image: url("assets/tex/grain-512.png"); background-size: 512px 512px;
               mix-blend-mode: soft-light; opacity: 0.12; pointer-events: none; z-index: 50; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.2f}" data-width="1080" data-height="1920">
      <div id="bg" data-composition-id="bg" data-composition-src="compositions/bg.html" data-start="0" data-duration="{DUR:.2f}"
           data-track-index="0" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:1"></div>
{hosts}
      <div id="grain" data-layout-ignore></div>
      <audio id="mix" class="clip" src="assets/audio/{"mix.wav" if HOOK == "A" else "mix-hookB.wav"}" data-start="0" data-media-start="0" data-duration="{DUR:.2f}" data-track-index="5" data-volume="1"></audio>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
      const M = window.MOTION, KNOCK = {next(p["t"] for p in PRESSES if p["id"] == "free")};
      const planes = Array.from(document.querySelectorAll(".plane"));
      const bgHost = document.getElementById("bg");
      // During a Pull, what was printed on the old sheet is cut along the new sheet's deckled edge, and anything
      // already on the new sheet shows only on the part that has arrived.
      function edgeClip(e, keepRight) {{
        const pts = [];
        for (let y = -40; y <= 1960; y += 8) pts.push(`${{(e + window.GBC_deckle(Math.max(0, Math.min(1920, y)))).toFixed(1)}}px ${{y}}px`);
        pts.push(keepRight ? "1200px 1960px" : "-120px 1960px", keepRight ? "1200px -40px" : "-120px -40px");
        return `polygon(${{pts.join(", ")}})`;
      }}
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
        (window.BEATS.pulls || []).forEach((P) => {{
          const out = document.getElementById(P.out), inn = document.getElementById(P.in);
          const on = t >= P.t && t < P.t + P.frames / 30 && window.GBC_pullAt && window.GBC_deckle;
          const pl = on ? window.GBC_pullAt(t) : null;
          if (out) out.style.clipPath = pl ? edgeClip(pl.edge, true) : "";
          if (inn) inn.style.clipPath = pl ? edgeClip(pl.edge, false) : "";
        }});
      }});
    </script>
  </body>
</html>
"""
open(f"{OUT}/index.html", "w").write(root)
print("hook", HOOK, "scenes", [s[0] for s in scenes])
