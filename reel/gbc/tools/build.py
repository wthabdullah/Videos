"""Writes the Green Business reel: beats.js, every scene composition and index.html.

Times are reel seconds (voiceover file time minus 0.35 s). Word times come from the forced transcript
(see audio/transcript.md). Music: 142 BPM, a downbeat on 3.20, so beats fall on 3.20 + n * 0.4225.

The cloth-bag version. Her story: a street choked with plastic bags (problem), she stitches cloth bags (solution),
she stocks a stall with them, sells, and keeps her own khata (business).
Run:  python3 tools/build.py [--hook C|D] [--flat]
  C  Stitch: two swatches of cloth, پیسہ کمانا and پلینیٹ کو بچانا, are stitched into one bag. ONE.
  D  Exam: an MCQ that says "Pick only one." Both bubbles get filled and "only one" is struck out.
The newspaper version (hooks A and B, a newspaper lifafa) is in git history at commit 973abe3.
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from art import defs, use, person, M as MAG, O as ORANGE, P as PLUM, C as CREAM, SKIN
from cloth import (fabric_defs, pinked, stitch, cloth_bag, bag_handles, bag_front, bag_patches, folded_bag,
                   fabric_stack, spool, sewing_machine, khata, NEW_ENTRY, writing_arm, OATC)

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = (sys.argv[sys.argv.index("--hook") + 1] if "--hook" in sys.argv else "C").upper()
assert HOOK in ("C", "D"), "hooks: C (stitch) or D (exam)"
FLAT = "--flat" in sys.argv          # comparison only: flat brand colour instead of paper
F = 1 / 30
DUR = 37.0
OAT_INK = PLUM
MIX = "#F2BA89"       # orange tint, only for the coins
AUDIO = f"mix-hook{HOOK}.wav"

# ------------------------------------------------------------------ timing (reel seconds)
# A Pull slides a new sheet over the old one. What was printed on the old sheet stays until the new sheet covers it.
PULLS = [{"t": 7.40, "frames": 14, "to": "oat", "out": "brand", "in": "stamps"},
         {"t": 27.28, "frames": 14, "to": "plum", "out": "board", "in": "best"}]
PULL_END = [round(p["t"] + p["frames"] * F, 4) for p in PULLS]
SHEETS = [{"t": 0, "sheet": "plum"}, {"t": PULL_END[0], "sheet": "oat"}, {"t": PULL_END[1], "sheet": "plum"}]
HOOK_END = 4.12       # the hook holds its last frame until just before "VSO" (4.13), then cuts

AR, UR = "Archivo GBC", "Noto Nastaliq Urdu"
def hero(id_, t, until, text, ink, baseline, color, depth=0.12, tex=None, out=4):
    return dict(id=id_, t=t, until=until, text=text, font=AR, weight=900, stretch="condensed", size=300, ink=ink,
                x=96, align="left", baseline=baseline, rtl=False, depth=depth, color=color, tex=tex, out=out)

PRESSES = [
    hero("one", 3.20, HOOK_END, "ONE", 440, 1236, ORANGE, 0.18, "ink-orange", out=1),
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
if HOOK != "C":
    PRESSES = [p for p in PRESSES if p["id"] != "one"]      # the exam hook answers with the pencil, not a word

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


def coin(id_, x, y, r=34):
    idattr = f' id="{id_}"' if id_ else ""
    return (f'<g{idattr}><g transform="translate({x} {y})"><circle r="{r}" fill="{MIX}" stroke="{PLUM}" stroke-width="6"/>'
            f'<circle r="{r - 12}" fill="none" stroke="{PLUM}" stroke-width="4" opacity=".55"/></g></g>')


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
    so the filter's voids show paper, not the busy panel art beneath."""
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


# Her workshop: she stands behind the table, holding the cloth she is making into a bag.
TBL_X, TBL_Y, TBL_S, TABLE_TOP = 348, 678, 1.2, 1215
HANDS = [(TBL_X + 93 * TBL_S, TBL_Y + 446 * TBL_S), (TBL_X + 236 * TBL_S, TBL_Y + 438 * TBL_S)]
BAG_X, BAG_Y, BAG_W = 420, 918, 250          # the bag in her hands: its body ends on her hands


def hands_svg():
    return "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{17 * TBL_S:.1f}" fill="{SKIN}" stroke="{PLUM}" stroke-width="{6 * TBL_S:.1f}"/>' for x, y in HANDS)


def table_art(px, ids=True, bag=False, head_rot=0):
    a, hd = (f"{px}-arm", f"{px}-head") if ids else ("", "")
    held = ""
    if bag:
        held = cloth_bag(px, BAG_X, BAG_Y, BAG_W) + hands_svg()
    return f"""{fabric_defs(px)}
      <g transform="translate({TBL_X} {TBL_Y}) scale({TBL_S})">{person(px, "table", arm_id=a, head_id=hd, head_rot=head_rot)}</g>
      {sewing_machine(px, 64, TABLE_TOP, 0.86)}
      {fabric_stack(px, 708, TABLE_TOP)}
      {spool(976, TABLE_TOP, 0.9)}
      <rect x="-20" y="{TABLE_TOP}" width="1120" height="60" fill="{MAG}" stroke="{PLUM}" stroke-width="6"/>
      <rect x="-20" y="{TABLE_TOP + 60}" width="1120" height="700" fill="{PLUM}"/>
      {held}"""


# Her stall: an awning, a rail of her bags on the back wall, the counter with her khata on it.
PEGS = [486, 606, 726, 846, 966]
PEG_Y = 1011
STOCK = ["cream", "mag", "oat", "mag", "cream"]


def pegs_svg():
    return "".join(f'<circle cx="{x}" cy="{PEG_Y}" r="8" fill="{PLUM}"/>' for x in PEGS)


def hanging_bag(px, i, idattr=""):
    return f'<g{idattr}>{cloth_bag(px, PEGS[i] - 56, PEG_Y - 15, 112, variant=STOCK[i])}</g>'


def shop_art(px, arm_rot=0, ids=True, stocked=False):
    stripes = "".join(f'<rect x="{x}" y="820" width="90" height="120" fill="{MAG if (i % 2 == 0) else CREAM}" stroke="{PLUM}" stroke-width="5"/>'
                      f'<path d="M{x} 940 Q{x + 45} 990 {x + 90} 940" fill="{MAG if (i % 2 == 0) else CREAM}" stroke="{PLUM}" stroke-width="5"/>'
                      for i, x in enumerate(range(-30, 1100, 90)))
    a, hd = (f"{px}-arm", f"{px}-head") if ids else ("", "")
    stock = "".join(hanging_bag(px, i) for i in range(len(PEGS))) if stocked else ""
    ledger = (f'<rect x="408" y="1212" width="150" height="28" rx="5" fill="{MAG}" stroke="{PLUM}" stroke-width="5"/>'
              f'<path d="M416 1220 L550 1220" stroke="{CREAM}" stroke-width="5"/>')
    folded = "".join(folded_bag(px, 818 + dx, y, 190 - 2 * dx, v) for dx, y, v in [(0, 1191, "cream"), (8, 1142, "mag")])   # two, below the rail
    return f"""{defs(px)}{fabric_defs(px)}
      <rect x="400" y="940" width="700" height="320" fill="{CREAM}" stroke="{PLUM}" stroke-width="6"/>
      <rect x="420" y="1004" width="680" height="10" rx="4" fill="{PLUM}"/>
      {stock}{pegs_svg()}
      {stripes}
      <g transform="translate(40 860)">{person(px, "stand", arm_id=a, head_id=hd, arm_rot=arm_rot)}</g>
      {ledger}{folded}
      <rect x="380" y="1240" width="720" height="60" fill="{MAG}" stroke="{PLUM}" stroke-width="6"/>
      <rect x="400" y="1300" width="700" height="640" fill="{PLUM}"/>"""


# Her khata, close: an insert shot from above. Coins on the page, her hand writing the sale in.
LG_X, LG_Y, LG_W, LG_H = 150, 806, 780, 352
ARM_S = 0.72


def ledger_art(px, ids=True):
    k = khata(px, LG_X, LG_Y, LG_W, LG_H, new_ids={"line": f"{px}-nl", "tick": f"{px}-nt"} if ids else None)
    tip = NEW_ENTRY["start"] if ids else (NEW_ENTRY["tick"][0] + 30, NEW_ENTRY["tick"][1] + 18)
    coins = "".join(coin(f"{px}-c{i}" if ids else "", x, y, 30) for i, (x, y) in enumerate([(606, 1104), (668, 1118), (636, 1080)]))
    return f"""{fabric_defs(px)}
      <g transform="rotate(-2 540 1000)">{k}
      {coins}
      {writing_arm(f"{px}-arm" if ids else "", tip[0], tip[1], ARM_S)}</g>"""


scenes = []   # (cid, start, dur, blend, body, script)

# ------------------------------------------------------------------ 1 the hook
if HOOK == "C":
    # Stitch. Two swatches hang one above the other with یا between them. On کس نے کہا they slide together and
    # squeeze یا out; on "you have to" the seam is stitched; on "pick" the handles go on: one cloth bag. ONE.
    # کس نے کہا stays up to the cut, so the last frame still asks the question instead of stating the rule.
    S, D = 0.0, HOOK_END + 0.03
    SWX, SWW, SWH = 220, 640, 238
    A_Y, B_Y, JOIN = 383, 791, 85
    TOP, SEAM, BOT = A_Y + JOIN, A_Y + JOIN + SWH, B_Y - JOIN + SWH       # 468, 706, 944 once joined
    MID = SWX + SWW / 2
    YA_SIZE, YA_DY = 96, 26                 # یا sits in the 170 px gap, its ink centred on where the seam will be

    def swatch(id_, y, fill, ink, text, size, base):
        # Nastaliq ink rises 1.65 em above the baseline (the kaf) and drops 0.4 em below it (measured), so 'base' is
        # set per swatch: the ink fits between the cloth edge and the seam stitches with about 12 px either side
        d = pinked(SWX, y, SWW, SWH, t=10)
        return (f'<g id="{id_}"><path d="{d}" fill="{fill}" stroke="{PLUM}" stroke-width="5" stroke-linejoin="round"/>'
                f'<path d="{d}" fill="url(#hc-weave)"/>'
                f'<text x="{MID}" y="{y + base}" text-anchor="middle" direction="rtl" font-family="Noto Nastaliq Urdu" '
                f'font-weight="700" font-size="{size}" fill="{ink}">{text}</text></g>')
    HL, HR = SWX + 0.35 * SWW, SWX + 0.65 * SWW        # handle feet; the right one stays clear of کس نے کہا
    def loop(x0, x1, rise, w_out, w_in, col, op=1.0):
        d = f"M{x0} {TOP + 12} C {x0} {TOP - rise}, {x1} {TOP - rise}, {x1} {TOP + 12}"
        return (f'<path d="{d}" fill="none" stroke="{PLUM}" stroke-width="{w_out}" stroke-linecap="round"/>'
                f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w_in}" stroke-linecap="round" opacity="{op}"/>')
    handles = loop(HL + 24, HR - 24, 140, 30, 13, MAG, .9) + loop(HL, HR, 176, 36, 17, CREAM)
    # box-stitched tabs where the handles are sewn on (a plain box: an X here would read as a crossed-out answer)
    patches = "".join(f'<rect x="{x - 18}" y="{TOP - 8}" width="36" height="58" rx="4" fill="{CREAM}" stroke="{PLUM}" stroke-width="5"/>'
                      f'<rect x="{x - 9}" y="{TOP + 2}" width="18" height="38" fill="none" stroke="{PLUM}" stroke-width="3" stroke-dasharray="6 4" opacity=".7"/>' for x in (HL, HR))
    sw = dict(w=5.5, dash="12 9")
    seams = (stitch(f"M{SWX + SWW - 22} {SEAM - 13} L{SWX + 22} {SEAM - 13}", col=PLUM, op=.85, **sw) +
             stitch(f"M{SWX + SWW - 22} {SEAM + 13} L{SWX + 22} {SEAM + 13}", col=CREAM, op=1, **sw))
    sides = "".join(stitch(f"M{x} {TOP + 18} L{x} {SEAM - 22}", col=PLUM, op=.85, **sw) + stitch(f"M{x} {SEAM + 22} L{x} {BOT - 18}", col=CREAM, op=1, **sw)
                    for x in (SWX + 20, SWX + SWW - 20))
    body = f"""
    {urp("kis", "کس نے کہا", 984, 309, 68)}
    <svg id="hc" data-layout-allow-overlap width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;left:0;top:0;overflow:visible">
      {fabric_defs("hc")}
      <defs>
        <clipPath id="hcCS"><rect id="hcRS" x="{SWX - 10}" y="{TOP}" width="{SWW + 20}" height="0"/></clipPath>
        <clipPath id="hcCH"><rect id="hcRH" x="{SWX + SWW}" y="{TOP}" width="0" height="{BOT - TOP}"/></clipPath>
      </defs>
      <g id="hcH" opacity="0">{handles}</g>
      {swatch("swB", B_Y, MAG, CREAM, "پلینیٹ کو بچانا", 90, 181)}
      {swatch("swA", A_Y, CREAM, PLUM, "پیسہ کمانا", 94, 170)}
      <text id="ya" x="{MID}" y="{SEAM + YA_DY}" text-anchor="middle" direction="rtl" font-family="Noto Nastaliq Urdu" font-weight="700" font-size="{YA_SIZE}" fill="{CREAM}">یا</text>
      <g clip-path="url(#hcCH)">{seams}</g>
      <g clip-path="url(#hcCS)">{sides}</g>
      <g id="hcP" opacity="0">{patches}</g>
    </svg>
    {cap("pick", "You have to pick only", 978, 58)}
    <div id="w-one" class="pressed"></div>
"""
    script = f"""
        // cloth, not card: both swatches sway a little on their top edges until they are pulled together
        tl.fromTo($("#swA"), {{ rotation: -0.8, svgOrigin: "{MID} {A_Y}" }}, {{ rotation: 0.7, svgOrigin: "{MID} {A_Y}", duration: 0.85, ease: "sine.inOut", yoyo: true, repeat: 1 }}, 0);
        tl.fromTo($("#swB"), {{ rotation: 0.7, svgOrigin: "{MID} {B_Y}" }}, {{ rotation: -0.8, svgOrigin: "{MID} {B_Y}", duration: 0.85, ease: "sine.inOut", yoyo: true, repeat: 1 }}, 0);
        // kis (1.71): the two halves meet and squeeze the "or" out
        tl.to($("#swA"), {{ y: {JOIN}, rotation: 0, duration: 8 * M.F, ease: M.move }}, L(1.71));
        tl.to($("#swB"), {{ y: {-JOIN}, rotation: 0, duration: 8 * M.F, ease: M.move }}, L(1.71));
        tl.to($("#ya"), {{ scaleY: 0, opacity: 0, svgOrigin: "{MID} {SEAM}", duration: 6 * M.F, ease: M.exit }}, L(1.71));
        M.print(tl, $("#kis"), L(1.71) + 4 * M.F, true, 10);   // after the top swatch has dropped clear of it
        // you have to (2.31): the seam is stitched, right to left, and the sides top to bottom
        tl.fromTo($("#hcRH"), {{ attr: {{ x: {SWX + SWW}, width: 0 }} }}, {{ attr: {{ x: {SWX - 10}, width: {SWW + 20} }}, duration: 10 * M.F, ease: M.move }}, L(2.31));
        tl.fromTo($("#hcRS"), {{ attr: {{ height: 0 }} }}, {{ attr: {{ height: {BOT - TOP} }}, duration: 10 * M.F, ease: M.move }}, L(2.31));
        M.print(tl, $("#pick"), L(2.31), false, 12);
        // pick (2.69): the handles go on. One bag.
        tl.set([$("#hcH"), $("#hcP")], {{ svgOrigin: "{MID} {TOP}" }}, 0);
        M.press(tl, [$("#hcH"), $("#hcP")], L(2.69));
        pressWord("one", $("#w-one"));
        M.leave(tl, [$("#hc"), $("#pick"), $("#kis")], L({HOOK_END}), 1);
"""
    scenes.append(("hook", S, D, "normal", body, script))
else:
    # Exam. An MCQ on a printed sheet: "Pick only one." A pencil hovers between the two answers while they are read,
    # backs off on کس نے کہا؟, then fills both bubbles (pick, only) and strikes out "only one" (one).
    S, D = 0.0, HOOK_END + 0.03
    CX, CY, CW, CH, CROT = 96, 300, 848, 650, -1.0
    # Nastaliq options at 100 px in 190 px line boxes: the baseline sits 1.597 em below the box top, the ink rises up to
    # 1.65 em above it (the kaf) and drops 0.4 em below (measured). Baselines 223 apart keep the two answers from interlocking.
    OPT, BL = 100, (343, 580)
    BUB = [(758, BL[0] - 50), (758, BL[1] - 50)]
    def to_frame(x, y):
        t = math.radians(CROT); dx, dy = x - CW / 2, y - CH / 2
        return (CX + CW / 2 + dx * math.cos(t) - dy * math.sin(t), CY + CH / 2 + dx * math.sin(t) + dy * math.cos(t))
    (ax, ay), (bx, by) = [to_frame(*b) for b in BUB]
    def fill_d(cx, cy):
        pts = [(-30, -24), (28, -30), (-36, -10), (34, -16), (-36, 6), (34, 0), (-32, 22), (30, 16), (-22, 34), (20, 30)]
        return "M" + " L".join(f"{cx + x} {cy + y}" for x, y in pts)
    bubbles = "".join(
        f'<circle cx="{x}" cy="{y}" r="44" fill="{CREAM}" stroke="{PLUM}" stroke-width="6"/>'
        f'<clipPath id="hdB{i}"><circle cx="{x}" cy="{y}" r="39"/></clipPath>'
        f'<g clip-path="url(#hdB{i})"><path id="fill{i}" d="{fill_d(x, y)}" fill="none" stroke="{MAG}" stroke-width="15" stroke-linecap="round" '
        f'stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1" opacity="0"/></g>'
        for i, (x, y) in enumerate(BUB))
    pencil = f"""<g transform="rotate(-54)">
        <path d="M0 0 L46 -17 L46 17 Z" fill="{CREAM}" stroke="{PLUM}" stroke-width="5" stroke-linejoin="round"/>
        <path d="M0 0 L15 -5.5 L15 5.5 Z" fill="{PLUM}"/>
        <rect x="46" y="-17" width="196" height="34" fill="{MAG}" stroke="{PLUM}" stroke-width="5"/>
        <path d="M50 -6 L238 -6" stroke="{CREAM}" stroke-width="4" opacity=".5"/>
        <rect x="242" y="-18" width="28" height="36" fill="{CREAM}" stroke="{PLUM}" stroke-width="5"/>
        <path d="M252 -18 L252 18 M260 -18 L260 18" stroke="{PLUM}" stroke-width="3" opacity=".6"/>
        <path d="M270 -17 L284 -17 Q298 -17 298 0 Q298 17 284 17 L270 17 Z" fill="{PLUM}" stroke="{PLUM}" stroke-width="5" stroke-linejoin="round"/>
      </g>"""
    body = f"""
    <div id="card" style="position:absolute;left:{CX}px;top:{CY}px;width:{CW}px;height:{CH}px;background:{CREAM};
         box-shadow:0 1px 0 rgba(30,5,25,.30),0 14px 32px rgba(20,3,16,.40);transform:rotate({CROT}deg);transform-origin:50% 50%">
      <div id="rule" style="position:absolute;left:58px;top:40px;font-family:'Archivo GBC',sans-serif;font-weight:700;font-size:84px;
           line-height:1;letter-spacing:-0.01em;color:{PLUM};white-space:nowrap">Pick <span id="oo">only one</span>.</div>
      <svg id="cardArt" width="{CW}" height="{CH}" viewBox="0 0 {CW} {CH}" style="position:absolute;left:0;top:0;overflow:visible">
        <path d="M58 152 L790 152" stroke="{PLUM}" stroke-width="3" opacity=".35"/>
        {bubbles}
        <path id="strike" d="M0 0 L1 0" fill="none" stroke="{MAG}" stroke-width="10" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1" opacity="0"/>
      </svg>
      <div id="oA" class="urp" lang="ur" dir="rtl" style="right:{CW - 678}px;top:{BL[0] - 1.597 * OPT:.0f}px;font-size:{OPT}px;line-height:{1.9 * OPT:.0f}px;color:{PLUM};opacity:1">پیسہ کمانا</div>
      <div id="oB" class="urp" lang="ur" dir="rtl" style="right:{CW - 678}px;top:{BL[1] - 1.597 * OPT:.0f}px;font-size:{OPT}px;line-height:{1.9 * OPT:.0f}px;color:{PLUM};opacity:1">پلینیٹ کو بچانا</div>
    </div>
    {urp("kis", "کس نے کہا؟", 860, 998, 100)}      <!-- ink 970..1198, right edge clear of the like/comment column -->
    <svg id="pencilS" data-layout-ignore width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;left:0;top:0;overflow:visible">
      <g id="pencil">{pencil}</g>
    </svg>
"""
    script = f"""
        // the strike sits on "only one", wherever the type put it
        const oo = $("#oo"), rule = $("#rule");
        const sx0 = rule.offsetLeft + oo.offsetLeft - 6, sx1 = sx0 + oo.offsetWidth + 12;
        const sy = rule.offsetTop + 44;               // through the middle of the lower-case letters
        $("#strike").setAttribute("d", `M${{sx0}} ${{sy + 3}} Q${{(sx0 + sx1) / 2}} ${{sy - 5}} ${{sx1}} ${{sy - 1}}`);
        const t = {CROT} * Math.PI / 180, cx = {CW / 2}, cy = {CH / 2};
        const fr = (x, y) => [{CX} + cx + (x - cx) * Math.cos(t) - (y - cy) * Math.sin(t), {CY} + cy + (x - cx) * Math.sin(t) + (y - cy) * Math.cos(t)];
        const [s0x, s0y] = fr(sx0, sy + 3), [s1x, s1y] = fr(sx1, sy - 1);
        const P = $("#pencil");
        const go = (x, y, at, frames, ease) => tl.to(P, {{ x, y, duration: frames * M.F, ease: ease || M.move }}, at);
        // undecided: it hovers over one answer, then the other, while they are read
        tl.set(P, {{ x: {ax + 34:.1f}, y: {ay - 44:.1f} }}, 0);
        go({ax + 22:.1f}, {ay - 34:.1f}, 0, 24, "sine.inOut");
        go({bx + 30:.1f}, {by - 40:.1f}, L(0.89), 8);
        go({bx + 20:.1f}, {by - 30:.1f}, L(0.89) + 8 * M.F, 8, "sine.inOut");
        go({ax + 30:.1f}, {ay - 24:.1f}, L(0.89) + 16 * M.F, 8);
        // kis: it backs off the paper
        go(1004, 452, L(1.71), 8);
        M.print(tl, $("#kis"), L(1.71), true, 10);
        // pick: the first bubble, only: the second, one: "only one" is struck out
        go({ax:.1f}, {ay:.1f}, L(2.56), 3);
        const scrib = (x, y, t0) => [[x - 18, y - 10], [x + 16, y - 2], [x - 16, y + 10], [x + 14, y + 16]]
          .forEach(([px, py], i) => go(px, py, t0 + i * M.F, 1, "none"));
        scrib({ax:.1f}, {ay:.1f}, L(2.66));
        go({bx:.1f}, {by:.1f}, L(2.66) + 4 * M.F, 2.8);
        scrib({bx:.1f}, {by:.1f}, L(2.89));
        go(s0x, s0y, L(2.89) + 4 * M.F, 4);
        go(s1x, s1y, L(3.20), 5, M.entrance);
        go(1150, 360, L(3.20) + 7 * M.F, 10);           // and leaves the frame: the last frame is the struck rule, both answers, the question
        // hidden dashes can still paint a round-cap dot, so each stroke is also invisible until it starts drawing
        [["#fill0", L(2.66)], ["#fill1", L(2.89)], ["#strike", L(3.20)]].forEach(([id, t0]) => {{ tl.set($(id), {{ opacity: 0 }}, 0); tl.set($(id), {{ opacity: 1 }}, t0); }});
        tl.fromTo($("#fill0"), {{ attr: {{ "stroke-dashoffset": 1 }} }}, {{ attr: {{ "stroke-dashoffset": 0 }}, duration: 4 * M.F, ease: "none" }}, L(2.66));
        tl.fromTo($("#fill1"), {{ attr: {{ "stroke-dashoffset": 1 }} }}, {{ attr: {{ "stroke-dashoffset": 0 }}, duration: 4 * M.F, ease: "none" }}, L(2.89));
        tl.fromTo($("#strike"), {{ attr: {{ "stroke-dashoffset": 1 }} }}, {{ attr: {{ "stroke-dashoffset": 0 }}, duration: 5 * M.F, ease: M.entrance }}, L(3.20));
        M.leave(tl, [$("#card"), $("#kis"), $("#pencilS")], L({HOOK_END}), 1);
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

# ------------------------------------------------------------------ 5 solution: she stitches cloth into a bag
S, D = 15.20, 1.95
SOL_ST = dict(w=6, dash="11 8", op=0.8)      # heavy enough to read as stitching at phone size
body = f"""
    {cap("s1", "Find a", 392, 80, PLUM)}
    <div id="w-solution" class="pressed"></div>
    <svg id="table" class="print" width="1080" height="1920" viewBox="0 0 1080 1920" style="left:0;top:0">
      {table_art("so")}
    </svg>
    <svg id="cloth" class="print" width="1080" height="1920" viewBox="0 0 1080 1920" style="left:0;top:0">
      {fabric_defs("sc")}
      <defs><clipPath id="scCS"><rect id="scRS" x="20" y="126" width="260" height="0"/></clipPath>
        <clipPath id="scCH"><rect id="scRH" x="30" y="130" width="0" height="24"/></clipPath></defs>
      <svg x="{BAG_X}" y="{BAG_Y}" width="{BAG_W}" height="{BAG_W * 1.2:.0f}" viewBox="0 0 300 360" overflow="visible">
        <g id="scH">{bag_handles("cream")}</g>
        {bag_front("sc", "cream", stitches=False, patches=False)}
        <g clip-path="url(#scCH)">{stitch("M44 142 L256 142", **SOL_ST)}</g>
        <g clip-path="url(#scCS)">{stitch("M56 134 L48 330", **SOL_ST)}{stitch("M244 134 L252 330", **SOL_ST)}</g>
        <g id="scP">{bag_patches("cream")}</g>
      </svg>
      {hands_svg()}
    </svg>
"""
script = """
        M.printDown(tl, $("#table"), L(15.22), 12);
        M.printDown(tl, $("#cloth"), L(15.30), 10);
        M.print(tl, $("#s1"), L(15.82));
        pressWord("solution", $("#w-solution"));
        // she stitches it: the side seams run down and the hem across (16.01), then the handles go on (16.30)
        tl.fromTo($("#scRS"), { attr: { height: 0 } }, { attr: { height: 214 }, duration: 7 * M.F, ease: M.move }, L(16.01));
        tl.fromTo($("#scRH"), { attr: { width: 0 } }, { attr: { width: 240 }, duration: 6 * M.F, ease: M.move }, L(16.01) + 3 * M.F);
        tl.set([$("#scH"), $("#scP")], { opacity: 0, svgOrigin: "150 120" }, 0);
        M.press(tl, [$("#scH"), $("#scP")], L(16.30));
        tl.fromTo($("#so-head"), { rotation: 0, svgOrigin: "160 180" }, { rotation: -8, svgOrigin: "160 180", duration: 8 * M.F, ease: M.entrance }, L(15.40));
        M.leave(tl, ["#s1", "#table", "#cloth"].map($), L(17.08));
"""
scenes.append(("solution", S, D, "multiply", body, script))

# ------------------------------------------------------------------ 6 business: her stall, then her khata
S, D = 17.15, 2.85
CUT = 18.83       # on the beat: from the stall to her khata
body = f"""
    {cap("u1", "Turn it into", 300, 80, PLUM)}
    {cap("u2", "a profitable", 392, 80, PLUM)}
    <div id="w-business" class="pressed"></div>
    <svg id="shop" class="print" width="1080" height="1920" viewBox="0 0 1080 1920" style="left:0;top:0">
      {shop_art("bu")}
    </svg>
    <svg id="stock" width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;left:0;top:0">
      {fabric_defs("bs")}
      {"".join(hanging_bag("bs", i, f' id="bs{i}"') for i in range(len(PEGS)))}
      {pegs_svg()}
    </svg>
    <svg id="ledger" width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;left:0;top:0;opacity:0">
      {ledger_art("bl")}
    </svg>
"""
NE = dict(NEW_ENTRY)
script = f"""
        M.printDown(tl, $("#shop"), L(17.18), 14);
        M.print(tl, $("#u1"), L(17.99));
        // her stock goes up on the rail, one bag after another
        [0, 1, 2, 3, 4].forEach((i) => {{
          const el = $("#bs" + i);
          tl.set(el, {{ opacity: 0, svgOrigin: [{", ".join(str(x) for x in PEGS)}][i] + " {PEG_Y}" }}, 0);
          M.press(tl, el, L(17.99) + M.stagger(i, 3, 5));
        }});
        tl.fromTo($("#bu-arm"), {{ rotation: 0, svgOrigin: "212 228" }}, {{ rotation: -48, svgOrigin: "212 228", duration: 12 * M.F, ease: M.move }}, L(17.99));
        M.print(tl, $("#u2"), L(19.19));
        // cut, on the beat, to her khata: the takings land on the page and she writes the sale in, then ticks it
        tl.set([$("#shop"), $("#stock")], {{ opacity: 0 }}, L({CUT}));
        tl.set($("#ledger"), {{ opacity: 1 }}, L({CUT}));
        ["#bl-c0", "#bl-c1", "#bl-c2"].forEach((c, i) => {{
          const t0 = L(18.86) + M.stagger(i, 2, 9);
          tl.set($(c), {{ opacity: 0 }}, 0); tl.set($(c), {{ opacity: 1 }}, t0);
          tl.fromTo($(c), {{ y: -520 }}, {{ y: 0, duration: 7 * M.F, ease: "power2.in" }}, t0);
        }});
        const arm = $("#bl-arm");
        const dx = {NE["end"][0] - NE["start"][0]:.1f}, ax = {NE["amount"][0] - NE["start"][0]:.1f}, tx = {NE["tick"][0] - NE["start"][0]:.1f};
        tl.fromTo(arm, {{ x: 30, y: -24 }}, {{ x: 0, y: 0, duration: 5 * M.F, ease: M.entrance }}, L({CUT}));
        tl.to(arm, {{ x: dx, duration: 9 * M.F, ease: "none" }}, L(19.12));
        [0, 1, 2, 3].forEach((i) => tl.to(arm, {{ y: i % 2 ? 3 : -3, duration: 2.25 * M.F, ease: "sine.inOut" }}, L(19.12) + i * 2.25 * M.F));
        [["#bl-nl", L(19.12)], ["#bl-nt", L(19.65)]].forEach(([id, t0]) => {{ tl.set($(id), {{ opacity: 0 }}, 0); tl.set($(id), {{ opacity: 1 }}, t0); }});   // no round-cap dot before they draw
        tl.fromTo($("#bl-nl"), {{ attr: {{ "stroke-dashoffset": 1 }} }}, {{ attr: {{ "stroke-dashoffset": 0 }}, duration: 9 * M.F, ease: "none" }}, L(19.12));
        tl.to(arm, {{ x: ax, y: 0, duration: 4 * M.F, ease: M.move }}, L(19.42));
        tl.set(document.querySelectorAll("#business .bl-nl-dot"), {{ opacity: 1 }}, L(19.55));
        tl.to(arm, {{ x: tx - 4, y: 4, duration: 2 * M.F, ease: M.move }}, L(19.58));
        tl.fromTo($("#bl-nt"), {{ attr: {{ "stroke-dashoffset": 1 }} }}, {{ attr: {{ "stroke-dashoffset": 0 }}, duration: 3 * M.F, ease: M.entrance }}, L(19.65));
        tl.to(arm, {{ x: tx + 22, y: -12, duration: 3 * M.F, ease: M.entrance }}, L(19.65));
        pressWord("business", $("#w-business"));
        M.leave(tl, ["#u1", "#u2", "#ledger"].map($), L(19.92));
"""
scenes.append(("business", S, D, "multiply", body, script))

# ------------------------------------------------------------------ 7 the board: her three scenes as comic panels, then the route
# Practical examples and real-life scenarios are her own three scenes, printed small: the street, the workshop and
# her khata. "A roadmap": a dashed route joins them and each is stamped with its step number, on the beat.
S, D = 19.95, PULL_END[1] - 19.95
PNW, PNH = 360, 270
PANELS = [  # id, x, y, art, viewBox crop, rotation, print time
    ("pn1", 96, 470, street_art("q1", arm_rot=-64, head_rot=7, ids=False), "0 805 1080 810", -1.2, 20.10),
    ("pn2", 520, 650, table_art("q2", ids=False, bag=True, head_rot=-8), "40 690 960 720", 1.0, 20.95),
    ("pn3", 96, 890, ledger_art("q3", ids=False), "130 690 820 615", -0.8, 21.79),   # the khata centred, not riding high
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
    {cap("url", "pmyp.gov.pk", 742, 88, extra="font-weight:800;letter-spacing:-0.005em")}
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
      <audio id="mix" class="clip" src="assets/audio/{AUDIO}" data-start="0" data-media-start="0" data-duration="{DUR:.2f}" data-track-index="5" data-volume="1"></audio>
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
