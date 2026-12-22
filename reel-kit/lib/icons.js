/* Icon discs: a magenta disc with a cream mark, drawn in a 120x120 box. REEL_ICONS.disc("name") returns SVG markup.
   Add a mark here once and every reel can use it. Marks are plain shapes, no text claims. */
(function () {
  const P = "#5D164D", O = "#EE842A", C = "#F6F1E9", MG = "#A7248D";
  const bub = (x, y, w, h, fill, tail) => `<path d="M${x + 10} ${y} H${x + w - 10} Q${x + w} ${y} ${x + w} ${y + 10} V${y + h - 10} Q${x + w} ${y + h} ${x + w - 10} ${y + h} H${tail ? x + 32 : x + w - 22} L${tail ? x + 18 : x + w - 10} ${y + h + 14} L${tail ? x + 22 : x + w - 36} ${y + h} H${x + 10} Q${x} ${y + h} ${x} ${y + h - 10} V${y + 10} Q${x} ${y} ${x + 10} ${y} Z" fill="${fill}" stroke="${P}" stroke-width="5" stroke-linejoin="round"/>`;
  const MARKS = {
    communication: bub(8, 28, 72, 44, C, true) + bub(48, 50, 66, 42, O, false),
    confidence: `<circle cx="60" cy="26" r="13" fill="${C}" stroke="${P}" stroke-width="5"/><path d="M60 42 V78 M60 78 L44 108 M60 78 L76 108 M60 52 L30 30 M60 52 L90 30" stroke="${C}" stroke-width="9" stroke-linecap="round" fill="none"/>`,
    decision: `<path d="M60 112 V66 M60 66 L30 30 M60 66 L90 30" stroke="${C}" stroke-width="12" stroke-linecap="round" fill="none"/><path d="M18 34 L30 26 L36 40 M102 34 L90 26 L84 40" stroke="${C}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" fill="none"/><circle cx="60" cy="66" r="9" fill="${O}" stroke="${P}" stroke-width="4"/>`,
    disagreement: bub(2, 30, 58, 36, C, true) + bub(60, 50, 58, 36, O, false) + `<text x="31" y="60" text-anchor="middle" font-family="Archivo GBC" font-weight="900" font-size="30" fill="${P}">!</text><text x="89" y="80" text-anchor="middle" font-family="Archivo GBC" font-weight="900" font-size="30" fill="${P}">?</text>`,
    wellbeing: `<path d="M60 104 Q14 74 14 46 Q14 22 37 22 Q52 22 60 38 Q68 22 83 22 Q106 22 106 46 Q106 74 60 104 Z" fill="${C}" stroke="${P}" stroke-width="5" stroke-linejoin="round"/><path d="M60 64 Q62 40 84 36 Q84 58 60 64 Z" fill="${O}" stroke="${P}" stroke-width="4" stroke-linejoin="round"/>`,
    book: `<path d="M16 34 Q38 26 60 36 Q82 26 104 34 V94 Q82 86 60 96 Q38 86 16 94 Z" fill="${C}" stroke="${P}" stroke-width="5" stroke-linejoin="round"/><path d="M60 36 V96" stroke="${P}" stroke-width="5"/>`,
    certificate: `<rect x="16" y="26" width="88" height="62" rx="6" fill="${C}" stroke="${P}" stroke-width="5"/><path d="M30 44 H90 M30 58 H72" stroke="${P}" stroke-width="5" stroke-linecap="round"/><circle cx="84" cy="88" r="14" fill="${O}" stroke="${P}" stroke-width="4"/><path d="M78 100 L74 114 L84 108 L94 114 L90 100" fill="${O}" stroke="${P}" stroke-width="3" stroke-linejoin="round"/>`,
    laptop: `<rect x="24" y="30" width="72" height="48" rx="5" fill="${C}" stroke="${P}" stroke-width="5"/><path d="M12 88 H108 L100 98 H20 Z" fill="${O}" stroke="${P}" stroke-width="5" stroke-linejoin="round"/>`,
    leaf: `<path d="M26 96 Q24 36 94 24 Q98 92 26 96 Z" fill="${C}" stroke="${P}" stroke-width="5" stroke-linejoin="round"/><path d="M30 92 Q56 62 82 38" stroke="${O}" stroke-width="6" stroke-linecap="round" fill="none"/>`,
    coin: `<circle cx="60" cy="60" r="34" fill="${O}" stroke="${P}" stroke-width="5"/><circle cx="60" cy="60" r="22" fill="none" stroke="${C}" stroke-width="5"/>`,
    people: `<circle cx="42" cy="44" r="13" fill="${C}" stroke="${P}" stroke-width="5"/><circle cx="80" cy="44" r="13" fill="${O}" stroke="${P}" stroke-width="5"/><path d="M20 96 Q20 66 42 66 Q64 66 64 96 Z" fill="${C}" stroke="${P}" stroke-width="5" stroke-linejoin="round"/><path d="M58 96 Q58 66 80 66 Q102 66 102 96 Z" fill="${O}" stroke="${P}" stroke-width="5" stroke-linejoin="round"/>`,
    check: `<path d="M28 62 L50 84 L94 36" stroke="${C}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
  };
  window.REEL_ICONS = {
    names: Object.keys(MARKS),
    mark: (k) => MARKS[k] || "",
    disc: (k) => `<svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="56" fill="${MG}" stroke="${P}" stroke-width="5"/>${MARKS[k] || ""}</svg>`,
  };
})();
