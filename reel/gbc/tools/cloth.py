"""Cloth-bag art for the reel: fabric, the tote bag, her workshop and the khata (ledger).
Flat style, plum outlines, palette only. Orange never appears here: it is kept for ONE, FREE and SIGN UP."""
from art import M, P, C, SKIN

SW = 6
OATC = "#EDE4D3"      # unbleached cotton, a shade darker than cream so it reads as cloth on the cream card


def fabric_defs(px):
    """Patterns, prefixed per scene: a fine weave and two block-print motifs (cream on magenta, magenta on cream)."""
    def motif(pid, ink, ground):
        return (f'<pattern id="{pid}" patternUnits="userSpaceOnUse" width="46" height="46">'
                f'<rect width="46" height="46" fill="{ground}"/>'
                f'<g fill="{ink}"><ellipse cx="23" cy="14" rx="4.5" ry="7"/><ellipse cx="23" cy="32" rx="4.5" ry="7"/>'
                f'<ellipse cx="14" cy="23" rx="7" ry="4.5"/><ellipse cx="32" cy="23" rx="7" ry="4.5"/></g>'
                f'<circle cx="23" cy="23" r="3.6" fill="{ground}"/><circle cx="23" cy="23" r="1.8" fill="{ink}"/>'
                f'<g fill="{ink}"><circle cx="0" cy="0" r="2.4"/><circle cx="46" cy="0" r="2.4"/><circle cx="0" cy="46" r="2.4"/><circle cx="46" cy="46" r="2.4"/></g>'
                f'</pattern>')
    return (f'<defs><pattern id="{px}-weave" patternUnits="userSpaceOnUse" width="7" height="7">'
            f'<path d="M0 1 L7 1 M1 0 L1 7" stroke="{P}" stroke-width="1.1" opacity=".09"/></pattern>'
            + motif(f"{px}-printM", M, C) + motif(f"{px}-printC", C, M) + "</defs>")


def pinked(x, y, w, h, t=9):
    """A rectangle cut with pinking shears: zigzag teeth all round. Returns a path d."""
    pts = []
    n = max(2, round(w / (2 * t)))
    for i in range(n):                       # top, left to right
        pts += [(x + (2 * i) * w / (2 * n), y), (x + (2 * i + 1) * w / (2 * n), y - t * 0.8)]
    m = max(2, round(h / (2 * t)))
    for i in range(m):                       # right, top to bottom
        pts += [(x + w, y + (2 * i) * h / (2 * m)), (x + w + t * 0.8, y + (2 * i + 1) * h / (2 * m))]
    for i in range(n):                       # bottom, right to left
        pts += [(x + w - (2 * i) * w / (2 * n), y + h), (x + w - (2 * i + 1) * w / (2 * n), y + h + t * 0.8)]
    for i in range(m):                       # left, bottom to top
        pts += [(x, y + h - (2 * i) * h / (2 * m)), (x - t * 0.8, y + h - (2 * i + 1) * h / (2 * m))]
    return "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in pts) + " Z"


def stitch(d, col=P, w=3.2, op=0.7, dash="9 7", id_="", extra=""):
    idattr = f' id="{id_}"' if id_ else ""
    return f'<path{idattr} d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash}" stroke-linecap="round" opacity="{op}"{extra}/>'


# ------------------------------------------------------------------ the tote
BAG_BODY = "M44 120 L256 120 L266 338 Q150 349 34 338 Z"
VARIANTS = {   # body, band, band motif pattern suffix, handle colour
    "cream": (C, M, "printC", C),
    "mag": (M, C, "printM", M),
    "oat": (OATC, M, "printC", OATC),
}


def bag_handles(variant="cream", back=True):
    body, band, motif, hcol = VARIANTS[variant]
    out = ""
    if back:
        out += (f'<path d="M116 124 C 116 50, 184 50, 184 124" fill="none" stroke="{P}" stroke-width="20" stroke-linecap="round"/>'
                f'<path d="M116 124 C 116 50, 184 50, 184 124" fill="none" stroke="{hcol}" stroke-width="9" stroke-linecap="round" opacity=".8"/>')
    out += (f'<path d="M94 128 C 94 22, 206 22, 206 128" fill="none" stroke="{P}" stroke-width="22" stroke-linecap="round"/>'
            f'<path d="M94 128 C 94 22, 206 22, 206 128" fill="none" stroke="{hcol}" stroke-width="10" stroke-linecap="round"/>')
    return out


def bag_patches(variant="cream"):
    hcol = VARIANTS[variant][3]
    return (f'<rect x="84" y="118" width="22" height="34" rx="3" fill="{hcol}" stroke="{P}" stroke-width="4"/>'
            f'<rect x="194" y="118" width="22" height="34" rx="3" fill="{hcol}" stroke="{P}" stroke-width="4"/>')


def bag_front(px, variant="cream", stitches=True, ids=None, patches=True):
    """The front panel. ids: optional dict naming the stitch paths so a scene can draw them on."""
    body, band, motif, hcol = VARIANTS[variant]
    ids = ids or {}
    cid = f"{px}-bodyclip-{variant}"
    st = ""
    if stitches:
        st = (stitch("M44 142 L256 142", id_=ids.get("hem", "")) +
              stitch("M56 134 L48 330", id_=ids.get("l", "")) + stitch("M244 134 L252 330", id_=ids.get("r", "")))
    return (f'<defs><clipPath id="{cid}"><path d="{BAG_BODY}"/></clipPath></defs>'
            f'<path d="{BAG_BODY}" fill="{body}"/>'
            f'<g clip-path="url(#{cid})"><rect x="20" y="226" width="260" height="62" fill="url(#{px}-{motif})"/>'
            f'<path d="M20 226 L280 226 M20 288 L280 288" stroke="{P}" stroke-width="3" opacity=".55"/>'
            f'<rect x="20" y="110" width="260" height="250" fill="url(#{px}-weave)"/></g>'
            f'<path d="{BAG_BODY}" fill="none" stroke="{P}" stroke-width="7" stroke-linejoin="round"/>'
            + (bag_patches(variant) if patches else "") + st)


def cloth_bag(px, x, y, w, id_="", variant="cream", shadow=False, rot=0):
    """A cloth tote: two soft handles, a block-printed band, hem and side stitches. viewBox 0 0 300 360."""
    h = w * 360 / 300
    idattr = f' id="{id_}"' if id_ else ""
    sh = (f'<ellipse cx="150" cy="344" rx="132" ry="11" fill="#1E0619" opacity=".30"/>') if shadow else ""
    rt = f' transform="rotate({rot} 150 200)"' if rot else ""
    return (f'<g{idattr}><svg x="{x}" y="{y}" width="{w}" height="{h:.0f}" viewBox="0 0 300 360" overflow="visible"><g{rt}>'
            f'{sh}{bag_handles(variant)}{bag_front(px, variant)}</g></svg></g>')


def folded_bag(px, x, y, w, variant="cream"):
    """A finished bag folded flat, for stacks: a low rectangle with the printed band showing."""
    body, band, motif, hcol = VARIANTS[variant]
    h = w * 0.26
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h:.0f}" rx="5" fill="{body}" stroke="{P}" stroke-width="5"/>'
            f'<rect x="{x + 3}" y="{y + h * 0.42:.0f}" width="{w - 6}" height="{h * 0.36:.0f}" fill="url(#{px}-{motif})"/>'
            f'<path d="M{x + 8} {y + h * 0.22:.0f} L{x + w - 8} {y + h * 0.22:.0f}" stroke="{P}" stroke-width="2.5" stroke-dasharray="7 6" opacity=".6"/>')


# ------------------------------------------------------------------ her workshop
def fabric_stack(px, x, y):
    """Folded lengths of cloth, bottom at y."""
    out, yy = [], y
    for w, h, fill, dx in [(230, 34, f"url(#{px}-printM)", 0), (214, 30, M, 10), (222, 30, OATC, 2), (206, 28, f"url(#{px}-printC)", 14)]:
        yy -= h
        out.append(f'<rect x="{x + dx}" y="{yy}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{P}" stroke-width="5"/>'
                   f'<path d="M{x + dx + w - 22} {yy + 4} Q{x + dx + w - 6} {yy + h / 2} {x + dx + w - 22} {yy + h - 4}" fill="none" stroke="{P}" stroke-width="3" opacity=".5"/>')
    return "".join(out)


def spool(x, y, s=1.0, thread=M):
    """A cotton reel standing on its base at (x, y)."""
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<rect x="-26" y="-12" width="52" height="12" rx="3" fill="{C}" stroke="{P}" stroke-width="5"/>'
            f'<rect x="-20" y="-66" width="40" height="54" fill="{thread}" stroke="{P}" stroke-width="5"/>'
            f'<path d="M-20 -54 L20 -48 M-20 -40 L20 -34 M-20 -26 L20 -20" stroke="{P}" stroke-width="2.5" opacity=".45"/>'
            f'<rect x="-26" y="-78" width="52" height="12" rx="3" fill="{C}" stroke="{P}" stroke-width="5"/></g>')


def scissors(x, y, s=1.0, rot=0):
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">'
            f'<path d="M0 -6 L120 -2 L0 6 Z" fill="{C}" stroke="{P}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="M0 -4 L112 8 L-2 10 Z" fill="{C}" stroke="{P}" stroke-width="5" stroke-linejoin="round"/>'
            f'<ellipse cx="-24" cy="-14" rx="20" ry="14" fill="none" stroke="{M}" stroke-width="9"/>'
            f'<ellipse cx="-24" cy="-14" rx="20" ry="14" fill="none" stroke="{P}" stroke-width="3" opacity=".7"/>'
            f'<ellipse cx="-20" cy="18" rx="20" ry="14" fill="none" stroke="{M}" stroke-width="9"/>'
            f'<ellipse cx="-20" cy="18" rx="20" ry="14" fill="none" stroke="{P}" stroke-width="3" opacity=".7"/>'
            f'<circle cx="4" cy="2" r="5" fill="{P}"/></g>')


def sewing_machine(px, x, y, s=1.0):
    """A hand-wheel sewing machine standing on (x, y), facing left: needle head on the left, wheel on the right.
    About 330 wide and 230 tall at s = 1."""
    return f"""<g transform="translate({x} {y}) scale({s})">
      <rect x="-6" y="-34" width="336" height="34" rx="6" fill="{P}" stroke="{P}" stroke-width="{SW}"/>
      <path d="M232 -34 L246 -170 L300 -170 L298 -34 Z" fill="{M}" stroke="{P}" stroke-width="{SW}" stroke-linejoin="round"/>
      <path d="M36 -150 Q36 -200 84 -200 L300 -200 Q316 -200 316 -184 L316 -150 Q316 -140 300 -140 L84 -140 L80 -104 L36 -104 Z"
            fill="{M}" stroke="{P}" stroke-width="{SW}" stroke-linejoin="round"/>
      <path d="M96 -184 L290 -184" stroke="{C}" stroke-width="4" stroke-linecap="round" opacity=".9"/>
      <path d="M96 -176 Q150 -168 200 -176" fill="none" stroke="{C}" stroke-width="3" stroke-linecap="round" opacity=".7"/>
      <rect x="52" y="-104" width="10" height="44" fill="{C}" stroke="{P}" stroke-width="4"/>
      <path d="M57 -60 L57 -44" stroke="{P}" stroke-width="3"/>
      <path d="M40 -44 L74 -44 L70 -36 L44 -36 Z" fill="{C}" stroke="{P}" stroke-width="4" stroke-linejoin="round"/>
      <circle cx="322" cy="-120" r="44" fill="{C}" stroke="{P}" stroke-width="{SW}"/>
      <circle cx="322" cy="-120" r="30" fill="none" stroke="{P}" stroke-width="4" opacity=".6"/>
      <circle cx="322" cy="-120" r="8" fill="{P}"/>
      <path d="M322 -120 L352 -100" stroke="{P}" stroke-width="7" stroke-linecap="round"/>
      <circle cx="356" cy="-98" r="8" fill="{M}" stroke="{P}" stroke-width="4"/>
      {spool(170, -200, 0.62)}
      <path d="M170 -248 Q120 -240 96 -206 L62 -150" fill="none" stroke="{M}" stroke-width="2.5" opacity=".9"/>
      <path d="M-40 -34 L120 -34 L126 -6 L-34 -6 Z" fill="{C}" stroke="{P}" stroke-width="4" stroke-linejoin="round" opacity=".95"/>
      <path d="M-30 -20 L118 -20" stroke="{P}" stroke-width="2.5" stroke-dasharray="7 6" opacity=".6"/>
    </g>"""


# ------------------------------------------------------------------ the khata: her ledger, cloth-bound
def _hash(n):
    n = (n ^ 61) ^ (n >> 16); n = (n + (n << 3)) & 0xFFFFFFFF; n ^= n >> 4
    n = (n * 0x27D4EB2D) & 0xFFFFFFFF; n ^= n >> 15
    return n / 0xFFFFFFFF


def scribble(x, y, length, seed, amp=9.0, word=(44, 92)):
    """Handwriting, right to left: words that start a little high and run down to the left, with humps and a tail.
    Returns (path d, dots). Deterministic per seed. Starts at the right so a dash reveal writes it right to left."""
    d, dots, cx, k = [], [], x, 0
    while cx > x - length + 20:
        wl = word[0] + _hash(seed * 131 + k) * (word[1] - word[0])
        wl = min(wl, cx - (x - length))
        if wl < 18: break
        y0 = y - 6 - _hash(seed * 71 + k) * 6
        humps = 2 + int(_hash(seed * 17 + k) * 3)
        seg = f"M{cx:.1f} {y0:.1f}"
        step = wl / humps
        for i in range(humps):
            hx = cx - (i + 0.5) * step; ex = cx - (i + 1) * step
            ey = y0 + (i + 1) * (10 / humps)
            hy = ey - amp * (0.6 + 0.8 * _hash(seed * 13 + k * 7 + i))
            seg += f" Q{hx:.1f} {hy:.1f} {ex:.1f} {ey:.1f}"
        seg += f" q-8 6 -14 2"
        d.append(seg)
        if _hash(seed * 29 + k) > 0.35:
            dots.append((cx - wl * (0.3 + 0.4 * _hash(seed * 37 + k)), y0 - amp * 1.9))
        if _hash(seed * 43 + k) > 0.6:
            dots.append((cx - wl * (0.2 + 0.5 * _hash(seed * 53 + k)), y + 12))
        cx -= wl + 16 + _hash(seed * 59 + k) * 10
        k += 1
    return " ".join(d), dots


def _end_x(d):
    """The left-most x a scribble reaches: where the pen finishes the line."""
    import re
    xs, cur = [], 0.0
    for tok in re.findall(r"[MQq][^MQq]*", d):
        v = [float(t) for t in re.findall(r"-?\d+\.?\d*", tok[1:])]
        if tok[0] == "M": cur = v[0]; xs.append(cur)
        elif tok[0] == "Q": cur = v[2]; xs.append(cur)
        elif tok[0] == "q": xs.append(cur + v[2])
    return min(xs)


def tick_d(x, y, s=1.0):
    return f"M{x - 14 * s:.1f} {y:.1f} L{x - 2 * s:.1f} {y + 13 * s:.1f} L{x + 22 * s:.1f} {y - 16 * s:.1f}"


NEW_ENTRY = {}   # where the newest entry sits in the last khata drawn: start, end, amount column, tick


def khata(px, x, y, w, h, new_ids=None, rows=8):
    """An open ledger seen from above: a magenta cloth cover, two ruled pages with an amount column each,
    old entries in plum, and (new_ids) the entry being written now plus its tick, each a separate path for a reveal.
    No real figures: entries and amounts are handwriting marks, not numbers."""
    new_ids = new_ids or {}
    sx = x + w / 2
    gap = h / (rows + 1.2)
    out = [f'<rect x="{x - 18}" y="{y - 16}" width="{w + 36}" height="{h + 32}" rx="12" fill="{M}" stroke="{P}" stroke-width="{SW}"/>',
           f'<path d="M{x} {y + 6} Q{x + w * 0.25} {y - 4} {sx} {y + 8} L{sx} {y + h} Q{x + w * 0.25} {y + h - 10} {x} {y + h - 4} Z" fill="{C}" stroke="{P}" stroke-width="5"/>',
           f'<path d="M{sx} {y + 8} Q{x + w * 0.75} {y - 4} {x + w} {y + 6} L{x + w} {y + h - 4} Q{x + w * 0.75} {y + h - 10} {sx} {y + h} Z" fill="{C}" stroke="{P}" stroke-width="5"/>',
           f'<rect x="{sx - 30}" y="{y + 8}" width="30" height="{h - 8}" fill="{P}" opacity=".10"/>',
           f'<rect x="{sx}" y="{y + 8}" width="22" height="{h - 8}" fill="{P}" opacity=".07"/>',
           f'<path d="M{sx} {y + 8} L{sx} {y + h}" stroke="{P}" stroke-width="4"/>']
    for i in range(1, rows + 1):
        yy = y + 14 + i * gap
        out.append(f'<path d="M{x + 14} {yy:.1f} L{sx - 12} {yy:.1f} M{sx + 12} {yy:.1f} L{x + w - 14} {yy:.1f}" stroke="{P}" stroke-width="2" opacity=".18"/>')
    # an amount column on the outer edge of each page (Urdu pages read right to left, the sums sit at the left)
    for cx in (x + 96, sx + 96):
        out.append(f'<path d="M{cx} {y + 18} L{cx} {y + h - 12} M{cx - 8} {y + 18} L{cx - 8} {y + h - 12}" stroke="{M}" stroke-width="2.5" opacity=".7"/>')
    ink = []
    def entry(px0, row, seed, length, tick=False, idd="", idt=""):
        yy = y + 14 + row * gap - 7
        dd, dots = scribble(px0, yy, length, seed)
        if row == 4 and px0 > sx:
            NEW_ENTRY.update(start=(px0, yy - 6), end=(_end_x(dd), yy + 2), amount=((x + 30 if px0 < sx else sx + 30) + 52, yy), y=yy)
        idattr = f' id="{idd}"' if idd else ""
        s = f'<path{idattr} d="{dd}" fill="none" stroke="{P}" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"' + (' pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1" opacity="0"' if idd else "") + '/>'
        s += "".join(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="3.6" fill="{P}"' + (f' class="{idd}-dot" opacity="0"' if idd else "") + '/>' for a, b in dots)
        # the amount: a short mark in the column, never a legible number
        ax = (x + 30) if px0 < sx else (sx + 30)
        ad, _ = scribble(ax + 52, yy, 46, seed + 500, amp=7, word=(40, 46))
        s += f'<path d="{ad}" fill="none" stroke="{P}" stroke-width="4.2" stroke-linecap="round"' + (f' class="{idd}-dot" opacity="0"' if idd else "") + '/>'
        if tick:
            tid = f' id="{idt}"' if idt else ""
            s += (f'<path{tid} d="{tick_d(ax + 2, yy - 4, 0.9)}" fill="none" stroke="{M}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"'
                  + (' pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1" opacity="0"' if idt else "") + '/>')
        return s
    left_x, right_x = sx - 26, x + w - 26
    for r, seed, ln in [(1, 3, w * 0.30), (2, 7, w * 0.26), (3, 11, w * 0.31), (4, 19, w * 0.22), (5, 23, w * 0.29), (6, 29, w * 0.25), (7, 31, w * 0.28)]:
        ink.append(entry(left_x, r, seed, ln, tick=(r in (2, 5, 7))))
    for r, seed, ln in [(1, 37, w * 0.29), (2, 41, w * 0.24), (3, 43, w * 0.27)]:
        ink.append(entry(right_x, r, seed, ln, tick=(r != 2)))
    ink.append(entry(right_x, 4, 47, w * 0.30, tick=True, idd=new_ids.get("line", ""), idt=new_ids.get("tick", "")))
    NEW_ENTRY["tick"] = ((sx + 30) + 2, NEW_ENTRY["y"] - 4)
    return "".join(out) + "".join(ink)


def writing_arm(id_, hx, hy, s=1.0, pen_id=""):
    """Her forearm coming in from the lower right, a sleeve in her kameez magenta, two bangles, a pen.
    (hx, hy) is the pen tip. Move the whole group to write."""
    pen = (f'<g{f" id={chr(34)}{pen_id}{chr(34)}" if pen_id else ""}>'
           f'<path d="M0 0 L10 -16 L96 -118 L114 -104 L28 -2 Z" fill="{P}" stroke="{P}" stroke-width="4" stroke-linejoin="round"/>'
           f'<path d="M0 0 L10 -16 L22 -6 Z" fill="{C}" stroke="{P}" stroke-width="3" stroke-linejoin="round"/>'
           f'<path d="M86 -106 L66 -84" stroke="{C}" stroke-width="5" stroke-linecap="round"/></g>')
    idattr = f' id="{id_}"' if id_ else ""
    return f"""<g{idattr}><g transform="translate({hx} {hy}) scale({s})">
      <path d="M58 -40 Q170 40 720 560" fill="none" stroke="{P}" stroke-width="84" stroke-linecap="round"/>
      <path d="M58 -40 Q170 40 720 560" fill="none" stroke="{M}" stroke-width="66" stroke-linecap="round"/>
      <path d="M150 30 Q190 70 232 98" fill="none" stroke="{P}" stroke-width="4" opacity=".45"/>
      {pen}
      <ellipse cx="62" cy="-36" rx="38" ry="34" fill="{SKIN}" stroke="{P}" stroke-width="{SW}"/>
      <path d="M36 -56 Q52 -66 70 -60" fill="none" stroke="{P}" stroke-width="4" stroke-linecap="round" opacity=".6"/>
      <ellipse cx="104" cy="-4" rx="14" ry="38" transform="rotate(-48 104 -4)" fill="none" stroke="{C}" stroke-width="8"/>
      <ellipse cx="104" cy="-4" rx="14" ry="38" transform="rotate(-48 104 -4)" fill="none" stroke="{P}" stroke-width="2.5" opacity=".6"/>
      <ellipse cx="118" cy="8" rx="14" ry="38" transform="rotate(-48 118 8)" fill="none" stroke="{M}" stroke-width="8"/>
      <ellipse cx="118" cy="8" rx="14" ry="38" transform="rotate(-48 118 8)" fill="none" stroke="{P}" stroke-width="2.5" opacity=".6"/>
    </g></g>"""
