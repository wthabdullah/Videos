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
      const from = rtl ? "inset(-20% -2% -20% 102%)" : "inset(-20% 102% -20% -2%)";
      tl.fromTo(el, { clipPath: from, opacity: 1 }, { clipPath: "inset(-20% -2% -20% -2%)", duration: frames * F, ease: M.entrance }, t);
    },
    // Hero words are sized by ink width (760 to 840 px). A press with ink: <px> gets its size set once.
    fitPress(p) {
      if (!p.ink || p._fitted) return p;
      const c = document.createElement("canvas").getContext("2d");
      const probe = 200;
      c.font = `${p.weight} ${probe}px "${p.font}"`; c.fontStretch = p.stretch || "normal";
      const m = c.measureText(p.text);
      p.size = Math.round(probe * p.ink / (m.actualBoundingBoxLeft + m.actualBoundingBoxRight));
      p._fitted = true; return p;
    },
    leave(tl, el, t, frames = 4) {
      tl.to(el, { opacity: 0, duration: frames * F, ease: M.exit }, t);
    },
  };
  window.MOTION = M;
})();
