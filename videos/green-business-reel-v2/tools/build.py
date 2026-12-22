"""Green Business reel, v2 (Hook D). Writes index.html: every scene, the camera and the captions.

Run:    python3 tools/build.py && python3 tools/mix.py && node tools/render.js
Times:  reel seconds = voiceover file seconds - 0.35. The page is driven by window.seek(t), so any frame can be drawn alone.
Layout: captions always sit in y 230-560. The action fills the frame below. Nothing that must be read goes below y 1500
        or, in the lower half, right of x 940 (the app's own buttons are there).
Urdu:   never put a clip-path or overflow on Nastaliq text. The kaaf's top stroke (dandi) is drawn well outside its text
        box, and a mask cuts it off. That was the fault in v1. Here Urdu only fades and scales.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from art import defs, use, person, M as MAG, O as ORANGE, P as PLUM, C as CREAM, SKIN
from cloth import (fabric_defs, stitch, cloth_bag, bag_handles, bag_front, bag_patches, fabric_stack, spool,
                   sewing_machine, khata, NEW_ENTRY, writing_arm, folded_bag, OATC)
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUR, MIX, WALL = 36.0, "#F2BA89", "#D8B9CD"

# ---------------------------------------------------------------- captions: (start, end, [(time, text, style)])
# style: "" plain, "k" key word (orange), "u" Urdu, "uk" Urdu key word
CAPS = [
    (4.13, 6.18, [(4.13, "VSO and PMYP’s", ""), (5.02, "Green Business course", "k")]),
    (6.21, 7.78, [(6.21, "اسی سوچ سے", "uk"), (6.95, "شروع ہوتا ہے", "u")]),
    (9.68, 11.46, [(9.68, "اور اس سے ایک پورا", "u")]),
    (11.63, 12.70, [(11.63, "In this course", ""), (12.05, "we teach you", "")]),
    (12.73, 14.46, [(12.73, "how to identify an", ""), (13.10, "environmental", ""), (13.69, "PROBLEM", "k")]),
    (14.49, 15.22, [(14.49, "in your area", "k")]),
    (15.30, 17.16, [(15.30, "how to find a", ""), (16.01, "SOLUTION", "k"), (16.55, "for that problem", "")]),
    (17.20, 19.05, [(17.20, "and how to", ""), (17.99, "turn it into", "")]),
    (19.10, 19.98, [(19.10, "a profitable", ""), (19.49, "BUSINESS", "k")]),
    (20.02, 21.90, [(20.02, "With practical", ""), (20.53, "EXAMPLES", "k")]),
    (21.95, 23.46, [(21.95, "and real-life", ""), (22.55, "SCENARIOS", "k")]),
    (23.53, 24.95, [(23.53, "This course gives you", ""), (24.31, "A ROADMAP", "k")]),
    (24.98, 27.28, [(24.98, "to start your own", ""), (26.05, "GREEN BUSINESS", "k")]),
    (28.75, 30.66, [(28.75, "It’s on the PMYP", ""), (29.75, "Digital Youth Hub", "k")]),
]
def plate(text, st, t, id_=""):
    cls = "pl" + (" key" if "k" in st else "") + (" ur" if "u" in st else "")
    lang = ' lang="ur" dir="rtl"' if "u" in st else ""
    return f'<div class="row"><span class="{cls}" data-t="{t}"{lang}>{text}</span></div>'
caps_html = "".join(f'<div class="caps" data-a="{a}" data-b="{b}">{"".join(plate(x, s, t) for t, x, s in ls)}</div>' for a, b, ls in CAPS)

def svg(id_, inner, extra=""):
    return f'<svg id="{id_}" width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;left:0;top:0;overflow:visible{extra}">{inner}</svg>'
def coin(id_, x, y, r=34):
    return (f'<g id="{id_}"><g transform="translate({x} {y})"><circle r="{r}" fill="{MIX}" stroke="{PLUM}" stroke-width="6"/>'
            f'<circle r="{r-12}" fill="none" stroke="{PLUM}" stroke-width="4" opacity=".55"/></g></g>')

# ---------------------------------------------------------------- 1 hook: the exam paper
BUB = [(842, 655), (842, 925)]
def fill_d(cx, cy, s=1.55):
    pts = [(-30, -24), (28, -30), (-36, -10), (34, -16), (-36, 6), (34, 0), (-32, 22), (30, 16), (-22, 34), (20, 30)]
    return "M" + " L".join(f"{cx + x*s:.0f} {cy + y*s:.0f}" for x, y in pts)
bub = "".join(f'<circle cx="{x}" cy="{y}" r="64" fill="{CREAM}" stroke="{PLUM}" stroke-width="9"/>'
              f'<clipPath id="bc{i}"><circle cx="{x}" cy="{y}" r="58"/></clipPath><g clip-path="url(#bc{i})">'
              f'<path id="fill{i}" class="draw" d="{fill_d(x, y)}" fill="none" stroke="{MAG}" stroke-width="25" stroke-linecap="round" stroke-linejoin="round" pathLength="1"/></g>'
              for i, (x, y) in enumerate(BUB))
pencil = f"""<g transform="rotate(-54) scale(1.7)"><path d="M0 0 L46 -17 L46 17 Z" fill="{CREAM}" stroke="{PLUM}" stroke-width="5" stroke-linejoin="round"/>
<path d="M0 0 L15 -5.5 L15 5.5 Z" fill="{PLUM}"/><rect x="46" y="-17" width="196" height="34" fill="{MAG}" stroke="{PLUM}" stroke-width="5"/>
<path d="M50 -6 L238 -6" stroke="{CREAM}" stroke-width="4" opacity=".5"/><rect x="242" y="-18" width="28" height="36" fill="{CREAM}" stroke="{PLUM}" stroke-width="5"/>
<path d="M270 -17 L284 -17 Q298 -17 298 0 Q298 17 284 17 L270 17 Z" fill="{PLUM}"/></g>"""
hook = f"""<div class="cam" id="hookcam"><div id="paper"></div>
<div id="rule">Pick <span id="oo">only one.</span></div>
{svg("hookart", f'<path d="M90 480 L950 480" stroke="{PLUM}" stroke-width="4" opacity=".35"/>{bub}<path id="strike" class="draw" d="M385 352 Q650 322 945 346" fill="none" stroke="{MAG}" stroke-width="24" stroke-linecap="round" pathLength="1"/>')}
<div class="opt ur" style="top:447px" lang="ur" dir="rtl">پیسہ کمانا</div><div class="opt ur" style="top:717px" lang="ur" dir="rtl">پلینیٹ کو بچانا</div>
<div id="kis" class="ur" lang="ur" dir="rtl">کس نے کہا؟</div>
<div id="both">BOTH.</div>{svg("pencilS", f'<g id="pencil">{pencil}</g>')}</div>"""

# ---------------------------------------------------------------- the street
PILE = [("bag", 540, 1270, 190, -8), ("bottle", 712, 1230, 96, 30), ("bagm", 650, 1300, 210, 6), ("bottle", 830, 1282, 96, -24),
        ("bottle", 590, 1205, 92, -60), ("bag", 770, 1186, 170, 12), ("bottle", 700, 1128, 96, 80), ("bagm", 860, 1330, 160, -10)]
MORE = [("bagm", 610, 1090, 170, -14), ("bottle", 800, 1040, 96, 24), ("bag", 690, 1010, 170, 10), ("bottle", 900, 1160, 92, -40),
        ("bagm", 780, 930, 160, 16), ("bag", 600, 960, 150, -20)]
def street(px, more=False, wide=0):
    x0, w = -20 - wide, 1120 + 2 * wide
    bricks = "".join(f'<path d="M{x0} {y} H{x0+w}" stroke="{PLUM}" stroke-width="4" opacity=".2"/>' for y in range(900, 1400, 70))
    bricks += "".join(f'<path d="M{x+(35 if j%2 else 0)} {900+j*70} v70" stroke="{PLUM}" stroke-width="4" opacity=".2"/>' for j in range(7) for x in range(70 - 140 * (wide // 140), 1080 + wide, 140))
    pile = "".join(use(px, s, x, y, ww, r) for s, x, y, ww, r in PILE)
    fall = "".join(use(px, s, x, y, ww, r, id_=f"{px}-f{i}") for i, (s, x, y, ww, r) in enumerate(MORE)) if more else ""
    pin = (f'<g transform="translate(540 1050) scale(1.5)"><g id="{px}-pin"><path d="M60 0 Q118 0 118 58 Q118 100 60 160 Q2 100 2 58 Q2 0 60 0 Z" fill="{ORANGE}" stroke="{PLUM}" stroke-width="6"/>'
           f'<circle cx="60" cy="58" r="22" fill="{CREAM}" stroke="{PLUM}" stroke-width="6"/></g></g>') if more else ""
    return f"""{defs(px).replace(ORANGE, MAG)}<rect x="{x0}" y="860" width="{w}" height="540" fill="{WALL}" stroke="{PLUM}" stroke-width="6"/>{bricks}
<rect x="{x0}" y="840" width="{w}" height="40" fill="{PLUM}"/><rect x="{x0}" y="1400" width="{w}" height="900" fill="{PLUM}"/>
<rect x="{x0}" y="1540" width="{w}" height="96" fill="{CREAM}" stroke="{PLUM}" stroke-width="6"/>
<path d="M40 1588 Q100 1572 160 1588 T280 1588 M600 1588 Q660 1572 720 1588 T840 1588" fill="none" stroke="{MAG}" stroke-width="6" stroke-linecap="round"/>
{use(px, "bagm", 380, 1548, 120, 14)}{pile}{fall}<g transform="translate(60 830)">{person(px, "stand", arm_id=px+"-arm", head_id=px+"-head")}</g>{pin}"""
leaf = f'<path d="M0 34 Q-46 -6 6 -58 Q52 -6 0 34 Z" fill="{MAG}" stroke="{PLUM}" stroke-width="6" stroke-linejoin="round"/><path d="M0 52 L4 -30" stroke="{PLUM}" stroke-width="6" stroke-linecap="round"/>'
thought = f"""<g id="thought"><circle cx="318" cy="962" r="11" fill="{CREAM}" stroke="{PLUM}" stroke-width="5"/><circle cx="346" cy="938" r="17" fill="{CREAM}" stroke="{PLUM}" stroke-width="5"/>
<rect x="366" y="800" width="312" height="172" rx="86" fill="{CREAM}" stroke="{PLUM}" stroke-width="6"/><g transform="translate(446 886)"><circle r="46" fill="{MIX}" stroke="{PLUM}" stroke-width="6"/><circle r="31" fill="none" stroke="{PLUM}" stroke-width="4" opacity=".55"/></g>
<path d="M522 864 v44 M500 886 h44" stroke="{PLUM}" stroke-width="9" stroke-linecap="round"/><g transform="translate(600 892)">{leaf}</g></g>"""

# ---------------------------------------------------------------- three stamps, one screen each
INK = """<filter id="ink" x="-5%" y="-8%" width="110%" height="116%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency="0.5" numOctaves="2" seed="7" result="n1"/>
<feDisplacementMap in="SourceGraphic" in2="n1" scale="5" xChannelSelector="R" yChannelSelector="G" result="rough"/>
<feTurbulence type="fractalNoise" baseFrequency="0.02 0.03" numOctaves="3" seed="12" result="n2"/><feColorMatrix in="n2" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -10 8.2" result="m"/>
<feComposite in="rough" in2="m" operator="in"/></filter>"""
def stamp(id_, word, size, base, rot, col, W=900, H=640, dx=0):
    return svg(id_, f'<g transform="translate(540 960) rotate({rot})"><g filter="url(#ink)"><rect x="{-W/2}" y="{-H/2}" width="{W}" height="{H}" rx="50" fill="none" stroke="{col}" stroke-width="26"/>'
               f'<rect x="{-W/2+38}" y="{-H/2+38}" width="{W-76}" height="{H-76}" rx="26" fill="none" stroke="{col}" stroke-width="7"/>'
               f'<text x="{dx}" y="{base}" text-anchor="middle" direction="rtl" font-family="Noto Nastaliq Urdu" font-weight="700" font-size="{size}" fill="{col}">{word}</text></g></g>', ";transform-origin:540px 960px")
def lab(id_, text): return f'<div id="{id_}" class="lab"><span class="pl">{text}</span></div>'

# ---------------------------------------------------------------- workshop
TX, TY, TS, TOP = 348, 678, 1.2, 1215
HANDS = [(TX + 93*TS, TY + 446*TS), (TX + 236*TS, TY + 438*TS)]
hands = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{17*TS:.1f}" fill="{SKIN}" stroke="{PLUM}" stroke-width="{6*TS:.1f}"/>' for x, y in HANDS)
BX, BY, BW = 420, 918, 250
SS = dict(w=6, dash="11 8", op=0.85)
def workshop(px, done=False):
    if done: bag = cloth_bag(px, BX, BY, BW)
    else:
        bag = f"""<defs><clipPath id="cs"><rect id="rS" x="20" y="126" width="260" height="0"/></clipPath><clipPath id="ch"><rect id="rH" x="30" y="130" width="0" height="24"/></clipPath></defs>
<svg x="{BX}" y="{BY}" width="{BW}" height="{BW*1.2:.0f}" viewBox="0 0 300 360" overflow="visible"><g id="wH">{bag_handles("cream")}</g>{bag_front(px, "cream", stitches=False, patches=False)}
<g clip-path="url(#ch)">{stitch("M44 142 L256 142", **SS)}</g><g clip-path="url(#cs)">{stitch("M56 134 L48 330", **SS)}{stitch("M244 134 L252 330", **SS)}</g><g id="wP">{bag_patches("cream")}</g></svg>"""
    return f"""{fabric_defs(px)}<g transform="translate({TX} {TY}) scale({TS})">{person(px, "table", arm_id=px+"-arm", head_id=px+"-head")}</g>
{sewing_machine(px, 64, TOP, .86)}{fabric_stack(px, 708, TOP)}{spool(976, TOP, .9)}<rect x="-60" y="{TOP}" width="1200" height="60" fill="{MAG}" stroke="{PLUM}" stroke-width="6"/>
<rect x="-60" y="{TOP+60}" width="1200" height="1100" fill="{PLUM}"/><g id="{px}-held">{bag}{hands}</g>"""

# ---------------------------------------------------------------- stall
PEGS, PEG_Y, STOCK = [486, 606, 726, 846, 966], 1011, ["cream", "mag", "oat", "mag", "cream"]
def hbag(px, i): return f'<g id="{px}-b{i}">{cloth_bag(px, PEGS[i]-56, PEG_Y-15, 112, variant=STOCK[i])}</g>'
def customer(px, n, kameez, dup):
    a = person(px + n, "stand", arm_id=f"{px}-{n}arm", head_id=f"{px}-{n}head").replace(f'"{MAG}"', f'"{kameez}"')
    if dup: a = a.replace(f'<path d="M100 216 Q160 262 220 216 L232 250 Q160 300 90 252 Z" fill="{PLUM}"', f'<path d="M100 216 Q160 262 220 216 L232 250 Q160 300 90 252 Z" fill="{dup}"')
    # mirrored, so she faces the stallholder; the bag she buys hangs from her near hand
    return f'<g id="{px}-{n}"><g transform="translate(330 0) scale(-1 1)">{a}</g><g id="{px}-{n}bag" transform="translate(37 408)">{cloth_bag(px, 0, 0, 112, variant="cream" if n == "c1" else "mag")}</g></g>'
def stall(px, live=True):
    stripes = "".join(f'<rect x="{x}" y="820" width="90" height="120" fill="{MAG if i%2==0 else CREAM}" stroke="{PLUM}" stroke-width="5"/><path d="M{x} 940 Q{x+45} 990 {x+90} 940" fill="{MAG if i%2==0 else CREAM}" stroke="{PLUM}" stroke-width="5"/>' for i, x in enumerate(range(-120, 1200, 90)))
    stock = "".join(hbag(px, i) for i in range(5))
    pegs = "".join(f'<circle cx="{x}" cy="{PEG_Y}" r="8" fill="{PLUM}"/>' for x in PEGS)
    led = f'<rect x="408" y="1212" width="150" height="28" rx="5" fill="{MAG}" stroke="{PLUM}" stroke-width="5"/>'
    fold = "".join(folded_bag(px, 818+d, y, 190-2*d, v) for d, y, v in [(0, 1191, "cream"), (8, 1142, "mag")])
    cust = (coin("k1", 0, 0, 26) + coin("k2", 0, 0, 26) + customer(px, "c1", CREAM, MAG) + customer(px, "c2", MIX, PLUM)) if live else ""
    return f"""{defs(px)}{fabric_defs(px)}<rect x="400" y="940" width="800" height="320" fill="{CREAM}" stroke="{PLUM}" stroke-width="6"/><rect x="420" y="1004" width="780" height="10" fill="{PLUM}"/>
{stock}{pegs}{stripes}<g transform="translate(40 860)">{person(px, "stand", arm_id=px+"-arm", head_id=px+"-head")}</g>{led}{fold}
<rect x="380" y="1240" width="820" height="60" fill="{MAG}" stroke="{PLUM}" stroke-width="6"/><rect x="400" y="1300" width="800" height="900" fill="{PLUM}"/>{cust}"""

# ---------------------------------------------------------------- khata
kh = khata("kh", 150, 806, 780, 352, new_ids={"line": "kh-nl", "tick": "kh-nt"})
NE = dict(NEW_ENTRY)
ledger = f"""{fabric_defs("kh")}<g transform="rotate(-3 540 1000)">{kh}{coin("kc0", 606, 1104, 30)}{coin("kc1", 668, 1118, 30)}{coin("kc2", 636, 1080, 30)}{writing_arm("kh-arm", NE["start"][0], NE["start"][1], .72)}</g>"""

# ---------------------------------------------------------------- roadmap: one road, three stops, the camera follows her bag
STOPS = [(400, 4300), (680, 2800), (400, 1300)]
ROAD = "M400 5400 C400 5000 400 4700 400 4300 C400 3500 680 3600 680 2800 C680 2000 400 1800 400 1300 C400 900 700 800 760 200"
def stop(i, x, y, art, vb, name):
    return (f'<g id="stop{i}"><circle cx="{x}" cy="{y}" r="352" fill="{PLUM}"/><clipPath id="sc{i}"><circle cx="{x}" cy="{y}" r="330"/></clipPath><circle cx="{x}" cy="{y}" r="330" fill="{CREAM}"/>'
            f'<g clip-path="url(#sc{i})"><svg x="{x-330}" y="{y-330}" width="660" height="660" viewBox="{vb}">{art}</svg></g><circle cx="{x}" cy="{y}" r="330" fill="none" stroke="{CREAM}" stroke-width="14"/>'
            f'<g transform="translate({x-250} {y-262})"><g id="num{i}"><circle r="84" fill="{ORANGE}" stroke="{PLUM}" stroke-width="10"/><text y="42" text-anchor="middle" font-family="Archivo GBC" font-weight="900" font-size="120" fill="{PLUM}">{i+1}</text></g></g>'
            f'<g transform="translate({x} {y+352})"><rect x="-300" y="-52" width="600" height="112" rx="16" fill="{CREAM}" stroke="{PLUM}" stroke-width="7"/><text y="26" text-anchor="middle" font-family="Archivo GBC" font-weight="800" font-size="64" fill="{PLUM}">{name}</text></g></g>')
roadmap = f"""<path d="{ROAD}" fill="none" stroke="{PLUM}" stroke-width="190" stroke-linecap="round"/><path id="road" d="{ROAD}" fill="none" stroke="{CREAM}" stroke-width="12" stroke-dasharray="46 40" stroke-linecap="round"/>
{stop(0, *STOPS[0], street("r1"), "0 800 900 900", "Find a problem")}{stop(1, *STOPS[1], workshop("r2", True), "120 690 800 800", "Make a solution")}{stop(2, *STOPS[2], stall("r3", False), "0 800 960 960", "Open your stall")}"""

# ---------------------------------------------------------------- end
logos = [("vso-standard.png", "VSO", 116), ("pmyp.png", "Prime Minister’s Youth Programme", 118), ("ukid.png", "UK International Development", 82), ("bargad.png", "Bargad", 96)]
end = f"""<div id="e-sign">SIGN UP</div><div id="e-name" class="c"><span class="pl">Green Business Course</span></div>
<div id="e-cert" class="c">Become a certified green entrepreneur</div><div id="e-url" class="c"><span class="pl key">pmyp.gov.pk</span></div>
<div id="e-q"><div class="ur" lang="ur" dir="rtl">آپ کے علاقے کا مسئلہ کیا ہے؟</div><b>Tell us in the comments</b></div>
<div id="e-logos">{"".join(f'<img src="assets/logos/{f}" alt="{a}" style="height:{h}px">' for f, a, h in logos)}</div>"""

# ---------------------------------------------------------------- scenes: id, in, out, background, body
def cam(id_, inner): return f'<div class="cam" id="{id_}">{svg(id_+"S", inner)}</div>'
SC = [
    ("s1", 0, 4.12, "plum", hook),
    ("s2", 4.12, 7.84, "oat", cam("c2", street("a") + thought)),
    ("s3", 7.84, 8.86, "oat", stamp("st1", "مسئلہ", 330, 85, -5, MAG) + lab("l1", "a problem")),
    ("s4", 8.86, 9.66, "mag", stamp("st2", "حل", 300, 75, 4, CREAM) + lab("l2", "its solution")),
    ("s5", 9.66, 11.78, "org", svg("wait", f'<rect x="110" y="660" width="860" height="600" rx="46" transform="rotate(-3 540 960)" fill="none" stroke="{PLUM}" stroke-width="12" stroke-dasharray="44 34" stroke-linecap="round"/>') + stamp("st3", "بزنس", 280, 118, -3, PLUM) + lab("l3", "a whole business")),
    ("s6", 11.46, 15.24, "oat", cam("c6", street("b", True))),
    ("s7", 15.24, 17.17, "oat", cam("c7", workshop("w"))),
    ("s8", 17.17, 21.92, "oat", cam("c8", stall("t"))),
    ("s9", 21.92, 23.50, "oat", cam("c9", ledger)),
    ("s10", 23.50, 27.62, "mag", cam("c10", roadmap)),
    ("s11", 27.32, 28.66, "plum", '<div id="b1" class="big">And the</div><div id="b2" class="big">best</div><div id="b3" class="big">part?</div>'),
    ("s12", 28.66, 30.68, "mag", '<div id="win"><i></i><i></i><i></i><img src="assets/footage/hub.png" alt="Digital Youth Hub home page"></div><div id="crd"><div><img src="assets/footage/course-card@2x.png" alt="Online Green Business Course"></div><span class="pl key">55 minutes</span></div>'),
    ("s13", 30.68, 32.42, "org", '<div id="f1">Completely</div><div id="f2">FREE</div>'),
    ("s14", 32.42, DUR + 1, "plum", end),
]
scenes = "".join(f'<section id="{i}" class="{bg}" style="z-index:{n+1}">{b}</section>' for n, (i, a, z, bg, b) in enumerate(SC))

CSS = """
@font-face{font-family:"Archivo GBC";src:url(assets/fonts/archivo-var.woff2);font-weight:100 900;font-stretch:62% 125%}
@font-face{font-family:"Noto Nastaliq Urdu";src:url(assets/fonts/nastaliq-700.woff2);font-weight:700}
*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;overflow:hidden;background:#5D164D;font-family:"Archivo GBC"}
section{position:absolute;inset:0;overflow:hidden;visibility:hidden}
.plum{background:#5D164D url(assets/tex/plum-sheet.jpg) center/1296px}.oat{background:#E8DFD0 url(assets/tex/oat-sheet.jpg) center/1296px}.mag{background:#A7248D}.org{background:#EE842A}
.cam{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0}
.ur{font-family:"Noto Nastaliq Urdu"!important;font-weight:700!important;letter-spacing:0!important}
#caps{position:absolute;inset:0;z-index:40}.caps{position:absolute;left:56px;top:236px;visibility:hidden}.row{height:122px;white-space:nowrap}.row:has(.ur){height:196px}
.pl{display:inline-block;background:#F6F1E9;color:#5D164D;font-weight:800;font-size:82px;line-height:1;letter-spacing:-.015em;padding:15px 26px 17px;border-radius:14px;box-shadow:0 5px 0 rgba(40,6,32,.35);transform-origin:0 50%;white-space:nowrap}
.pl.key{background:#EE842A}.pl.ur{font-size:82px;line-height:176px;height:182px;padding:0 64px 0 36px}
#paper{position:absolute;left:36px;top:172px;width:960px;height:930px;background:#F6F1E9;box-shadow:0 20px 50px rgba(20,3,16,.5);transform:rotate(-1.2deg)}
#rule{position:absolute;left:92px;top:276px;font-weight:800;font-size:134px;line-height:1;letter-spacing:-.03em;color:#5D164D;white-space:nowrap}
.opt{position:absolute;right:322px;font-size:118px;line-height:380px;color:#5D164D;white-space:nowrap}
#kis{position:absolute;left:0;width:950px;text-align:center;top:1130px;font-size:172px;line-height:440px;color:#F6F1E9;white-space:nowrap;transform-origin:50% 50%}
#both{position:absolute;left:362px;top:226px;font-weight:900;font-stretch:75%;font-size:216px;line-height:.86;padding:22px 34px 20px;letter-spacing:-.02em;background:#EE842A;color:#5D164D;border-radius:20px;box-shadow:0 12px 0 rgba(40,6,32,.4);transform-origin:50% 50%}
.lab{position:absolute;left:0;right:0;top:1330px;text-align:center}.lab .pl{font-size:96px;transform-origin:50% 50%}
.big{position:absolute;left:70px;color:#F6F1E9;font-weight:900;font-stretch:75%;font-size:330px;line-height:.9;letter-spacing:-.03em;white-space:nowrap;transform-origin:0 60%}#b1{top:400px;font-size:250px}#b2{top:640px}#b3{top:930px;color:#EE842A}
#win{position:absolute;left:40px;top:590px;width:1000px;height:494px;background:#5D164D;border-radius:22px;padding:42px 8px 8px;box-shadow:0 24px 50px rgba(20,3,16,.45);overflow:hidden}#win img{width:984px;display:block}#win i{position:relative;top:-28px;left:14px;display:inline-block;width:16px;height:16px;border-radius:9px;background:#F6F1E9;margin-right:10px;margin-bottom:-20px}
#win img{position:absolute;left:8px;top:46px}
#crd{position:absolute;left:110px;top:1010px;width:820px}#crd div{height:366px;overflow:hidden;border-radius:26px;background:#fff;box-shadow:0 24px 50px rgba(20,3,16,.5)}#crd img{width:852px;margin:-14px 0 0 -16px;display:block}#crd .pl{position:absolute;right:-40px;top:-46px;transform:rotate(4deg);font-size:84px}
#f1{position:absolute;left:64px;top:470px;font-weight:800;font-size:170px;letter-spacing:-.03em;color:#5D164D}#f2{position:absolute;left:50px;top:640px;font-weight:900;font-stretch:62%;font-size:520px;line-height:1;letter-spacing:-.03em;color:#5D164D;transform-origin:50% 50%;white-space:nowrap}
.c{position:absolute;left:0;right:0;text-align:center;white-space:nowrap}.c .pl{transform-origin:50% 50%}
#e-sign{position:absolute;left:0;right:0;top:190px;text-align:center;font-weight:900;font-stretch:75%;font-size:272px;line-height:1;letter-spacing:-.02em;color:#EE842A}
#e-name{top:496px}#e-name .pl{font-size:80px}#e-cert{top:634px;font-weight:600;font-size:50px;color:#F6F1E9}#e-url{top:724px}#e-url .pl{font-size:112px}
#e-q{position:absolute;left:90px;top:916px;width:850px;height:330px;background:#A7248D;border-radius:44px;text-align:center;color:#F6F1E9;transform-origin:80% 100%}#e-q .ur{font-size:64px;line-height:200px;white-space:nowrap}#e-q b{display:block;font-weight:700;font-size:50px;margin-top:20px}
#e-q:after{content:"";position:absolute;right:120px;bottom:-38px;border:20px solid transparent;border-top-color:#A7248D;border-right-color:#A7248D}
#e-logos{position:absolute;left:70px;top:1310px;width:900px;height:160px;background:#fff;border-radius:20px;display:flex;align-items:center;justify-content:space-around;padding:0 14px}
.draw{stroke-dasharray:1 1;stroke-dashoffset:1;opacity:0}
#grain{position:absolute;inset:0;z-index:50;background:url(assets/tex/grain-512.png);mix-blend-mode:soft-light;opacity:.12}
"""
JS = r"""
const F=1/30,$=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
gsap.defaults({ease:"power3.out"});const tl=gsap.timeline({paused:true});
const on=(e,t)=>{tl.set(e,{opacity:0},0);tl.set(e,{opacity:1},t)};
const slam=(e,t,s=1.5,d=5)=>{on(e,t);tl.fromTo(e,{scale:s},{scale:1,duration:d*F,ease:"power4.in"},t)};
const pop=(e,t,s=.8)=>{on(e,t);tl.fromTo(e,{scale:s},{scale:1,duration:6*F,ease:"back.out(1.7)"},t)};
const draw=(e,t,d)=>{tl.set(e,{opacity:1},t);tl.fromTo(e,{strokeDashoffset:1},{strokeDashoffset:0,duration:d,ease:"none"},t)};
// camera: world point (cx,cy) sits at screen (540,1010), scale s
const V=(cx,cy,s)=>({x:540-cx*s,y:1010-cy*s,scale:s});
const cam=(id,a,...keys)=>{tl.set(id,V(...a),0);keys.forEach(([t0,t1,v,e])=>tl.to(id,{...V(...v),duration:t1-t0,ease:e||"sine.inOut"},t0))};
const shake=(e,t,a=14)=>[a,-a*.7,a*.4,-a*.2,0].forEach((v,i)=>tl.set(e,{y:v},t+i*F));
function build(){
 // captions
 $$(".pl[data-t]").forEach(p=>{const w=p.offsetWidth,mx=908;if(w>mx)p.style.zoom=mx/w;const t=+p.dataset.t;tl.set(p,{opacity:0},0);tl.set(p,{opacity:1},t);tl.fromTo(p,{scale:p.classList.contains("key")?1.22:1.06},{scale:1,duration:4*F},t)});
 // 1 hook: she answers in the first second, then answers again
 const P="#pencil",go=(x,y,t,f,e)=>tl.to(P,{x,y,duration:f*F,ease:e||"power2.inOut"},t);
 const scr=(x,y,t,n)=>{for(let i=0;i<n;i++)go(x+(i%2?-36:36),y-36+72*i/n,t+i*1.5*F,1.5,"none")};
 tl.set(P,{x:850,y:610},0);scr(842,655,.1,8);draw("#fill0",.1,12*F);go(905,790,.62,6);go(880,900,.95,8);go(900,870,1.25,10,"sine.inOut");
 scr(842,925,1.74,7);draw("#fill1",1.74,10*F);pop("#kis",1.71,.7);shake("#hookcam",1.74,8);
 go(385,352,2.5,8);go(395,340,2.8,8,"sine.inOut");draw("#strike",3.12,5*F);go(945,346,3.12,5,"none");go(1400,100,3.34,6,"power2.in");
 slam("#both",3.36,1.8,4);tl.set("#both",{rotation:-5},0);
 tl.fromTo("#hookcam",{scale:1.0,transformOrigin:"500px 700px"},{scale:1.035,duration:3.3,ease:"none"},0);tl.to("#hookcam",{scale:1.09,duration:.7,ease:"power2.out"},3.49);shake("#hookcam",3.5,16);
 // 2 she is thinking it over
 cam("#c2",[215,985,2.3],[4.12,6.0,[245,1000,2.05],"sine.out"],[6.05,6.6,[400,975,1.6],"power3.inOut"],[6.6,7.84,[412,980,1.68],"none"]);
 tl.fromTo("#a-head",{rotation:-3,svgOrigin:"160 180"},{rotation:5,svgOrigin:"160 180",duration:.5},4.5);tl.to("#a-head",{rotation:-4,duration:.4},6.1);
 gsap.set("#thought",{svgOrigin:"320 965"});pop("#thought",6.3,.3);
 // 3-5 one stamp, one screen
 [["#st1",7.95,"#l1"],["#st2",8.93,"#l2"],["#st3",10.69,"#l3"]].forEach(([s,t,l],i)=>{slam(s,t-3*F,1.7,3);shake("#s"+(3+i),t,18);pop(l,t+5*F,.85);tl.to(s,{scale:1.05,duration:1,ease:"none"},t+2*F)});
 tl.fromTo("#wait rect",{strokeDashoffset:0},{strokeDashoffset:-160,duration:1.03,ease:"none"},9.66);tl.set("#wait",{opacity:0},10.69);
 // 6 the street: more plastic keeps landing
 tl.fromTo("#s6",{x:-1130},{x:0,duration:9*F,ease:"power3.inOut"},11.46);
 cam("#c6",[540,1050,1],[11.8,13.2,[600,1090,1.12],"none"],[13.2,13.75,[725,1190,1.52],"power3.inOut"],[13.75,14.4,[725,1180,1.56],"none"],[14.4,14.85,[560,1130,1.14],"power3.inOut"],[14.85,15.24,[560,1130,1.17],"none"]);
 [12.05,12.45,12.85,13.25,13.69,14.1].forEach((t,i)=>{on("#b-f"+i,t-7*F);tl.fromTo("#b-f"+i,{y:-900,rotation:(i%2?50:-40),transformOrigin:"50% 50%"},{y:0,rotation:0,duration:7*F,ease:"power2.in"},t-7*F)});
 tl.to("#b-arm",{rotation:-64,svgOrigin:"212 228",duration:.3},13.5);tl.to("#b-head",{rotation:8,svgOrigin:"160 180",duration:.3},12.3);
 on("#b-pin",14.42);tl.fromTo("#b-pin",{y:-500},{y:0,duration:5*F,ease:"power2.in"},14.42);
 // 7 the bag gets made
 cam("#c7",[540,980,1.3],[15.24,16.0,[540,1020,1.45],"none"],[16.0,16.35,[545,950,1.62],"power3.inOut"],[16.35,17.17,[545,945,1.68],"none"]);
 tl.to("#w-head",{rotation:-8,svgOrigin:"160 180",duration:.3},15.5);
 tl.fromTo("#rS",{attr:{height:0}},{attr:{height:214},duration:.55,ease:"none"},15.75);tl.fromTo("#rH",{attr:{width:0}},{attr:{width:240},duration:.4,ease:"none"},16.05);
 gsap.set(["#wH","#wP"],{svgOrigin:"150 120"});pop("#wH",16.45,.4);on("#wP",16.5);
 [0,1,2,3,4,5].forEach(i=>tl.to("#w-held",{y:i%2?0:-5,duration:.09,ease:"none"},15.75+i*.09));
 tl.to("#w-held",{y:-26,duration:.25},16.8);
 // 8 match cut: the same bag, on the rail. Stock, sale, sale.
 cam("#c8",[486,1052,4.1],[17.17,17.35,[486,1052,3.95],"none"],[17.35,17.95,[560,1130,1.12],"power3.inOut"],[17.95,19.1,[570,1130,1.16],"none"],[19.1,19.55,[530,1130,1.26],"power3.inOut"],[19.55,20.2,[540,1130,1.29],"none"],[20.2,20.7,[570,1130,1.12],"power3.inOut"],[20.7,21.92,[560,1120,1.2],"none"]);
 [1,2,3,4].forEach(i=>{gsap.set("#t-b"+i,{svgOrigin:[486,606,726,846,966][i]+" 1011"});pop("#t-b"+i,17.6+i*.1,.3);tl.fromTo("#t-b"+i,{rotation:9},{rotation:0,duration:.5,ease:"elastic.out(1,.4)"},17.6+i*.1)});
 const A="#t-arm";tl.to(A,{rotation:-48,svgOrigin:"212 228",duration:.35},17.95);tl.to(A,{rotation:0,duration:.3},18.8);
 const walk=(id,a,b,t0,t1)=>{const n=Math.round((t1-t0)/.16);tl.set(id,{x:a,y:880},0);tl.to(id,{x:b,duration:t1-t0,ease:"none"},t0);for(let i=0;i<n;i++)tl.to(id,{y:i%2?880:866,duration:(t1-t0)/n,ease:"sine.inOut"},t0+i*(t1-t0)/n);tl.set(id,{y:880},t1)};
 const buy=(c,bag,k,from,at,t)=>{ // c walks in, the bag leaves the rail, the coin crosses the counter
  walk("#t-"+c,1250,at,from,t-.12);tl.set("#t-"+c+"bag",{opacity:0},0);
  const px=[486,606,726,846,966][bag];tl.to("#t-b"+bag,{x:at+93-px,y:297,duration:.28,ease:"power2.inOut"},t);tl.set("#t-b"+bag,{opacity:0},t+.29);tl.set("#t-"+c+"bag",{opacity:1},t+.28);
  tl.to(A,{rotation:-60,duration:.2},t-.1);tl.to(A,{rotation:0,duration:.3},t+.4);
  tl.set(k,{opacity:0},0);tl.set(k,{opacity:1},t+.3);tl.fromTo(k,{x:at+60},{x:483,duration:.36,ease:"none"},t+.3);tl.fromTo(k,{y:1240},{y:1010,duration:.18,ease:"power2.out"},t+.3);tl.to(k,{y:1188,duration:.18,ease:"power2.in"},t+.48)};
 buy("c1",2,"#k1",18.1,640,19.12);tl.to("#t-c1",{x:1300,duration:.75,ease:"power1.in"},20.05);
 buy("c2",3,"#k2",20.1,660,21.0);tl.to("#t-head",{rotation:7,svgOrigin:"160 180",duration:.3},19.2);
 // 9 the sale goes in the book
 cam("#c9",[600,1010,1.55],[21.92,23.5,[640,990,1.85],"none"]);
 [0,1,2].forEach(i=>{on("#kc"+i,21.95+i*.09);tl.fromTo("#kc"+i,{y:-600},{y:0,duration:6*F,ease:"power2.in"},21.95+i*.09)});
 const ar="#kh-arm";tl.fromTo(ar,{x:120,y:90},{x:0,y:0,duration:.25},21.95);tl.to(ar,{x:NE.dx,duration:.7,ease:"none"},22.25);for(let i=0;i<8;i++)tl.to(ar,{y:i%2?4:-4,duration:.0875,ease:"sine.inOut"},22.25+i*.0875);
 [["#kh-nl",22.25,.7],["#kh-nt",23.12,.12]].forEach(([e,t,d])=>{tl.set(e,{opacity:1},t);tl.fromTo(e,{attr:{"stroke-dashoffset":1}},{attr:{"stroke-dashoffset":0},duration:d,ease:"none"},t)});
 tl.set(".kh-nl-dot",{opacity:1},22.95);tl.to(ar,{x:NE.tx,y:4,duration:.12},22.98);tl.to(ar,{x:NE.tx+22,y:-12,duration:.12},23.12);
 // 10 the road
 cam("#c10",[400,4620,1],[23.5,24.1,[430,4280,1],"power2.out"],[24.1,24.55,[430,4250,1.02],"none"],[24.55,25.15,[640,2790,1.02],"power3.inOut"],[25.15,25.75,[640,2755,1.04],"none"],[25.75,26.35,[430,1290,1.02],"power3.inOut"],[26.35,27.62,[430,1270,1.12],"none"]);
 tl.fromTo("#road",{strokeDashoffset:0},{strokeDashoffset:-1200,duration:4.1,ease:"none"},23.5);
 [23.95,25.17,26.35].forEach((t,i)=>{pop("#num"+i,t,.2)});
 // 11
 tl.fromTo("#s11",{x:-1130},{x:0,duration:9*F,ease:"power3.inOut"},27.32);
 slam("#b1",27.67,1.2,3);slam("#b2",27.95,1.35,3);slam("#b3",28.15,1.35,3);
 // 12
 tl.fromTo("#win",{y:700,rotation:4},{y:0,rotation:-1.5,duration:.4},28.66);tl.to("#win",{scale:1.03,duration:1.6,ease:"none"},29.06);
 tl.fromTo("#crd",{y:1000,rotation:-6},{y:0,rotation:2,duration:.4},29.6);slam("#crd .pl",30.05,1.5,4);
 // 13
 pop("#f1",30.71,.9);slam("#f2",31.38,1.6,3);shake("#s13",31.47,22);tl.to("#f2",{scale:1.05,duration:.9,ease:"none"},31.52);tl.fromTo("#f1",{x:-30},{x:0,duration:.7,ease:"none"},30.71);
 // 14
 slam("#e-sign",32.44,1.35,3);shake("#s14",32.5,12);pop("#e-name",32.75,.9);pop("#e-cert",33.05,.96);pop("#e-url",33.45,.85);tl.fromTo("#e-logos",{y:700},{y:0,duration:.35},33.2);pop("#e-q",33.95,.6);
 tl.to("#e-q",{scale:1.045,duration:1.8,ease:"none"},34.2);
 tl.to("#e-url",{scale:1.05,duration:.18,yoyo:true,repeat:1,ease:"sine.inOut"},34.7);
}
const h=n=>{n=(n^61)^(n>>>16);n=(n+(n<<3))|0;n^=n>>>4;n=Math.imul(n,0x27d4eb2d);n^=n>>>15;return(n>>>0)/4294967295};
window.seek=t=>{tl.seek(Math.max(t,1e-4),false);SC.forEach(([i,a,b])=>$("#"+i).style.visibility=t>=a-1e-4&&t<b-1e-4?"visible":"hidden");
 $$(".caps").forEach(c=>c.style.visibility=t>=+c.dataset.a-1e-4&&t<+c.dataset.b?"visible":"hidden");
 const k=Math.floor(t*15);$("#grain").style.backgroundPosition=`${h(k*2+1)*512|0}px ${h(k*2+2)*512|0}px`;return $$("svg").length};
window.ready=Promise.all([document.fonts.load('700 100px "Noto Nastaliq Urdu"',"کس"),document.fonts.load('900 100px "Archivo GBC"'),...[...document.images].map(i=>i.decode())]).then(()=>{build();seek(+(new URLSearchParams(location.search).get("t")||0))});
"""
data = f'const DUR={DUR},SC={json.dumps([[i, a, z] for i, a, z, *_ in SC])},NE={json.dumps({"dx": NE["end"][0]-NE["start"][0], "tx": NE["tick"][0]-NE["start"][0]-4})};'
open(f"{OUT}/index.html", "w").write(f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><title>Green Business Course reel</title><style>{CSS}</style></head><body>\n<svg width="0" height="0" style="position:absolute"><defs>{INK}</defs></svg>\n{scenes}\n<div id="caps">{caps_html}</div><div id="grain"></div>\n<script src="vendor/gsap.min.js"></script><script>{data}{JS}</script></body></html>\n')
print("wrote index.html,", len(SC), "scenes")
