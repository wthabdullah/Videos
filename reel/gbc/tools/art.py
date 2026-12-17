"""SVG art helpers for the reel scenes. Palette only (plus one skin tone)."""
M, O, P, C, W, SKIN = "#A7248D", "#EE842A", "#5D164D", "#F6F1E9", "#FFFFFF", "#8A5A3C"
SW = 6  # outline width


def defs(px):
    """Symbols, prefixed per scene so ids stay unique in the assembled page."""
    return f"""
<defs>
  <symbol id="{px}-bottle" viewBox="0 0 70 160" overflow="visible">
    <path d="M18 52 Q18 38 26 32 L26 16 L44 16 L44 32 Q52 38 52 52 L52 146 Q52 154 44 154 L26 154 Q18 154 18 146 Z" fill="{W}" stroke="{P}" stroke-width="{SW}" stroke-linejoin="round"/>
    <rect x="24" y="4" width="22" height="14" rx="3" fill="{O}" stroke="{P}" stroke-width="{SW}"/>
    <rect x="18" y="80" width="34" height="34" fill="{M}" stroke="{P}" stroke-width="{SW}"/>
    <path d="M30 60 L30 70" stroke="{P}" stroke-width="4" stroke-linecap="round"/>
  </symbol>
  <symbol id="{px}-bag" viewBox="0 0 150 140" overflow="visible">
    <path d="M44 44 Q40 8 62 8 Q78 8 74 44 M80 44 Q76 10 96 10 Q114 10 108 44" fill="none" stroke="{P}" stroke-width="{SW}" stroke-linecap="round"/>
    <path d="M14 46 Q75 30 138 46 L130 124 Q75 140 22 126 Z" fill="{C}" stroke="{P}" stroke-width="{SW}" stroke-linejoin="round"/>
    <path d="M50 70 Q60 90 52 108 M96 66 Q86 88 98 110" fill="none" stroke="{P}" stroke-width="4" stroke-linecap="round"/>
  </symbol>
  <symbol id="{px}-bagm" viewBox="0 0 150 140" overflow="visible">
    <path d="M44 44 Q40 8 62 8 Q78 8 74 44 M80 44 Q76 10 96 10 Q114 10 108 44" fill="none" stroke="{P}" stroke-width="{SW}" stroke-linecap="round"/>
    <path d="M14 46 Q75 30 138 46 L130 124 Q75 140 22 126 Z" fill="{M}" stroke="{P}" stroke-width="{SW}" stroke-linejoin="round"/>
    <path d="M50 70 Q60 90 52 108 M96 66 Q86 88 98 110" fill="none" stroke="{P}" stroke-width="4" stroke-linecap="round"/>
  </symbol>
  <symbol id="{px}-note" viewBox="0 0 240 110" overflow="visible">
    <rect x="3" y="3" width="234" height="104" rx="8" fill="{C}" stroke="{P}" stroke-width="{SW}"/>
    <rect x="18" y="18" width="204" height="74" rx="4" fill="none" stroke="{M}" stroke-width="5"/>
    <circle cx="178" cy="55" r="22" fill="{M}" stroke="{P}" stroke-width="4"/>
    <path d="M40 42 L110 42 M40 58 L95 58 M40 74 L120 74" stroke="{P}" stroke-width="6" stroke-linecap="round"/>
  </symbol>
</defs>"""


def use(px, sym, x, y, w, rot=0, cls="", id_=""):
    h = {"bottle": w * 160 / 70, "bag": w * 140 / 150, "bagm": w * 140 / 150, "note": w * 110 / 240}[sym]
    idattr = f' id="{id_}"' if id_ else ""
    clsattr = f' class="{cls}"' if cls else ""
    return (f'<g{idattr}{clsattr}><g transform="translate({x} {y}) rotate({rot} {w/2:.0f} {h/2:.0f})">'
            f'<use href="#{px}-{sym}" width="{w}" height="{h:.0f}"/></g></g>')


def person(px, pose="stand", arm_id="", head_id="", arm_rot=0, head_rot=0):
    """A young woman in an everyday kameez, shalwar and dupatta. viewBox 0 0 320 760.
    pose: 'stand' (full figure) or 'table' (from the waist up, for scenes behind a table)."""
    arm_attr = f' id="{arm_id}"' if arm_id else ""
    head_attr = f' id="{head_id}"' if head_id else ""
    legs = "" if pose == "table" else f"""
    <path d="M118 520 L106 700 L146 700 L160 560 L174 700 L214 700 L202 520 Z" fill="{C}" stroke="{P}" stroke-width="{SW}" stroke-linejoin="round"/>
    <path d="M96 700 L150 700 L152 726 L92 726 Z M170 700 L224 700 L228 726 L168 726 Z" fill="{P}" stroke="{P}" stroke-width="{SW}" stroke-linejoin="round"/>"""
    return f"""
  <g class="person">
    {legs}
    <!-- kameez -->
    <path d="M104 214 Q160 196 216 214 L236 560 Q160 584 84 560 Z" fill="{M}" stroke="{P}" stroke-width="{SW}" stroke-linejoin="round"/>
    <path d="M160 222 L160 300" stroke="{P}" stroke-width="5" stroke-linecap="round"/>
    <!-- back arm -->
    <path d="M110 226 Q78 330 92 430" fill="none" stroke="{P}" stroke-width="40" stroke-linecap="round"/>
    <path d="M110 226 Q78 330 92 430" fill="none" stroke="{M}" stroke-width="28" stroke-linecap="round"/>
    <circle cx="93" cy="446" r="17" fill="{SKIN}" stroke="{P}" stroke-width="{SW}"/>
    <!-- dupatta over the shoulders -->
    <path d="M100 216 Q160 262 220 216 L232 250 Q160 300 90 252 Z" fill="{P}" stroke="{P}" stroke-width="{SW}" stroke-linejoin="round"/>
    <path d="M220 218 Q246 330 230 470 L210 466 Q222 340 206 236 Z" fill="{P}"/>
    <!-- neck and head -->
    <g{head_attr}{f' transform="rotate({head_rot} 160 180)"' if head_rot else ""}>
      <rect x="146" y="168" width="28" height="44" rx="10" fill="{SKIN}" stroke="{P}" stroke-width="{SW}"/>
      <path d="M112 112 Q112 52 162 52 Q212 52 210 116 Q208 170 162 182 Q114 172 112 112 Z" fill="{SKIN}" stroke="{P}" stroke-width="{SW}"/>
      <path d="M108 118 Q100 40 164 38 Q224 40 214 118 Q204 76 168 70 Q130 72 108 118 Z" fill="{P}" stroke="{P}" stroke-width="{SW}" stroke-linejoin="round"/>
      <path d="M108 118 Q96 170 120 200 Q110 160 118 120 Z" fill="{P}"/>
      <path d="M140 112 Q148 106 156 112 M174 112 Q182 106 190 112" fill="none" stroke="{P}" stroke-width="5" stroke-linecap="round"/>
      <circle cx="148" cy="126" r="5" fill="{P}"/><circle cx="182" cy="126" r="5" fill="{P}"/>
      <path d="M166 130 Q170 144 164 148" fill="none" stroke="{P}" stroke-width="4" stroke-linecap="round"/>
      <path d="M152 158 Q166 166 180 158" fill="none" stroke="{P}" stroke-width="5" stroke-linecap="round"/>
    </g>
    <!-- front arm, animatable from the shoulder -->
    <g{arm_attr}{f' transform="rotate({arm_rot} 212 228)"' if arm_rot else ""}>
      <path d="M212 228 Q246 320 236 420" fill="none" stroke="{P}" stroke-width="40" stroke-linecap="round"/>
      <path d="M212 228 Q246 320 236 420" fill="none" stroke="{M}" stroke-width="28" stroke-linecap="round"/>
      <circle cx="236" cy="438" r="17" fill="{SKIN}" stroke="{P}" stroke-width="{SW}"/>
    </g>
  </g>"""


def pin(id_):
    return (f'<g id="{id_}"><path d="M60 0 Q118 0 118 58 Q118 100 60 160 Q2 100 2 58 Q2 0 60 0 Z" '
            f'fill="{O}" stroke="{P}" stroke-width="{SW}"/><circle cx="60" cy="58" r="22" fill="{C}" '
            f'stroke="{P}" stroke-width="{SW}"/></g>')
