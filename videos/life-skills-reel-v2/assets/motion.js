/* v2 motion language: three verbs (Press, Print, Pull) and three named eases. No back, elastic or bounce. */
(function () {
  function bezier(x1, y1, x2, y2) {
    // Solve x(u) = x for u by Newton then bisection; return y(u). Pure function, so seek-safe.
    const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx;
    const cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
    const X = (u) => ((ax * u + bx) * u + cx) * u, Y = (u) => ((ay * u + by) * u + cy) * u;
    const dX = (u) => (3 * ax * u + 2 * bx) * u + cx;
    return function (x) {
      if (x <= 0) return 0; if (x >= 1) return 1;
      let u = x;
      for (let i = 0; i < 8; i++) { const d = X(u) - x; const s = dX(u); if (Math.abs(d) < 1e-6) return Y(u); if (Math.abs(s) < 1e-6) break; u -= d / s; }
      let lo = 0, hi = 1; u = x;
      for (let i = 0; i < 30; i++) { const v = X(u); if (Math.abs(v - x) < 1e-6) break; if (v < x) lo = u; else hi = u; u = (lo + hi) / 2; }
      return Y(u);
    };
  }
  const F = 1 / 30;
  const M = {
    F,
    entrance: bezier(0.16, 1, 0.3, 1),
    move: bezier(0.77, 0, 0.175, 1),
    exit: bezier(0.7, 0, 0.84, 0),
    // Seeded integer hash -> 0..1. Same input, same output.
    hash(n) { n = (n ^ 61) ^ (n >>> 16); n = (n + (n << 3)) | 0; n ^= n >>> 4; n = Math.imul(n, 0x27d4eb2d); n ^= n >>> 15; return (n >>> 0) / 4294967295; },
    // Uneven stagger: base * i^0.8 plus -1, 0 or +1 frame from the item's seed.
    stagger(i, baseFrames, seed) { return (baseFrames * Math.pow(i, 0.8) + (Math.floor(M.hash(seed * 131 + i) * 3) - 1)) * F; },
    // Press: 104% -> 100% over 3 frames, opacity in 2 frames. No overshoot.
    press(tl, el, t) {
      tl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: 2 * F, ease: "none" }, t);
      tl.fromTo(el, { scale: 1.04 }, { scale: 1, duration: 3 * F, ease: M.entrance }, t);
    },
    // Print: a mask travels in reading direction over 12 frames; the text itself never moves.
    print(tl, el, t, rtl = false, frames = 12) {
      const from = rtl ? "inset(-60% -20% -60% 120%)" : "inset(-20% 102% -20% -2%)";
      tl.fromTo(el, { clipPath: from, opacity: 1 }, { clipPath: rtl ? "inset(-60% -20% -60% -20%)" : "inset(-20% -2% -20% -2%)", duration: frames * F, ease: M.entrance }, t);
    },
    // Print downwards: for photos and illustrations, like paper leaving a printer.
    printDown(tl, el, t, frames = 14) {
      tl.fromTo(el, { clipPath: "inset(-4% -4% 104% -4%)", opacity: 1 }, { clipPath: "inset(-4% -4% -4% -4%)", duration: frames * F, ease: M.entrance }, t);
      tl.set(el, { clipPath: "none" }, t + frames * F);   // so a print's shadow is not cut off once it has landed
    },
    measure(text, font, size, weight, stretch, rtl) {
      const c = document.createElement("canvas").getContext("2d");
      c.font = `${weight} ${size}px "${font}"`; c.fontStretch = stretch || "normal"; c.direction = rtl ? "rtl" : "ltr";
      return c.measureText(text);
    },
    // Hero words are sized by ink width (760 to 840 px). A press with ink: <px> gets its size set once.
    // A press with after: [{ text, size }] sits to the left of those words on the right axis (Urdu phrases).
    fitPress(p) {
      if (p._fitted) return p;
      if (p.ink) {
        const m = M.measure(p.text, p.font, 200, p.weight, p.stretch, p.rtl);
        p.size = Math.round(200 * p.ink / (m.actualBoundingBoxLeft + m.actualBoundingBoxRight));
      }
      if (p.after) {
        let x = p.axis;
        p.after.forEach((w) => { x -= M.measure(w.text, p.font, w.size, p.weight, p.stretch, p.rtl).width + (p.gap || 28); });
        p.x = x;
      }
      if (p.centre) p.x += M.measure(p.text, p.font, p.size, p.weight, p.stretch, p.rtl).width / 2;
      p._fitted = true; return p;
    },
    // Place a DOM element exactly where the sheet's dent for this press is drawn.
    placePress(el, p) {
      M.fitPress(p);
      el.textContent = p.text;
      const m = M.measure(p.text, p.font, p.size, p.weight, p.stretch, p.rtl);
      const left = p.align === "right" ? p.x - m.width : p.x;
      Object.assign(el.style, { position: "absolute", left: left + "px", top: p.baseline - m.fontBoundingBoxAscent + "px",
        fontFamily: `"${p.font}"`, fontWeight: p.weight, fontStretch: p.stretch === "condensed" ? "75%" : "normal",
        fontSize: p.size + "px", lineHeight: (m.fontBoundingBoxAscent + m.fontBoundingBoxDescent) + "px",
        color: p.color, letterSpacing: "0px", whiteSpace: "nowrap", transformOrigin: "50% 60%" });
      // Ink, not flat colour: a tile with slight density changes and tiny voids, clipped to the letters.
      if (p.tex) Object.assign(el.style, { color: "transparent", backgroundImage: `url(assets/tex/${p.tex}.png)`,
        backgroundSize: "1024px 1024px", backgroundPosition: `${-Math.round(left)}px 0px`,
        webkitBackgroundClip: "text", backgroundClip: "text" });
      return m;
    },
    fontsFor(list) {
      return Promise.all(list.map((p) => document.fonts.load(`${p.weight} ${p.size || 200}px "${p.font}"`, p.text)));
    },
    leave(tl, el, t, frames = 4) {
      tl.to(el, { opacity: 0, duration: frames * F, ease: M.exit }, t);
    },
  };
  window.MOTION = M;
})();
