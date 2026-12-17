/* Shared motion moves for the reel. Four moves only: slam, slab wipe, punch-in, zoom-through.
   All seek-safe: fromTo tweens and sets on a paused timeline, no clocks or randomness. */
(function () {
  const F = 1 / 30;
  const G = {
    F,
    // Slam: 130% -> 100% over 7 frames, back-out overshoot.
    slam(tl, el, t, opts = {}) {
      tl.fromTo(el, { scale: opts.from || 1.3, opacity: 0 },
        { scale: 1, opacity: 1, duration: 7 * F, ease: "back.out(1.7)" }, t);
    },
    // Caption group: element .cap with .line > .slab + .tx, words as .wd[data-t] (seconds, local).
    // Slab wipes over 5 frames, text lands 2 frames later; each word appears on its own timestamp.
    cap(tl, el, start, end) {
      tl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: F, ease: "none" }, start);
      el.querySelectorAll(".line").forEach((ln, i) => {
        const s = ln.querySelector(".slab");
        const lt = Math.max(start, parseFloat(ln.dataset.t || start) - 2 * F);
        if (s) tl.fromTo(s, { scaleX: 0 }, { scaleX: 1, duration: 5 * F, ease: "power3.out" }, lt);
      });
      el.querySelectorAll(".wd").forEach((w) => {
        const wt = Math.max(start + 2 * F, parseFloat(w.dataset.t));
        tl.fromTo(w, { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 5 * F, ease: "power4.out" }, wt);
      });
      el.querySelectorAll(".hot").forEach((h) => {
        const ht = Math.max(start + 2 * F, parseFloat(h.dataset.t));
        tl.fromTo(h, { color: getComputedStyle(h).color, scale: 1 },
          { color: "#EE842A", scale: 1.13, duration: 5 * F, ease: "back.out(2)" }, ht);
      });
      tl.to(el, { opacity: 0, duration: 3 * F, ease: "power2.in" }, end - 3 * F);
      tl.set(el, { opacity: 0, visibility: "hidden" }, end);
    },
    // Punch-in: slow scale across the shot so nothing sits still.
    punch(tl, el, dur, from = 1.05, to = 1.12) {
      tl.fromTo(el, { scale: from }, { scale: to, duration: dur, ease: "sine.out" }, 0);
    },
    // Drop an item into a pile: falls from above and settles with a small bounce.
    drop(tl, el, t, dy = -420) {
      tl.fromTo(el, { y: dy, opacity: 0 }, { y: 0, opacity: 1, duration: 10 * F, ease: "bounce.out" }, t);
    },
    // Fit each caption line to a max width once at build time (deterministic layout, not per frame).
    fit(scope, maxW = 800) {
      scope.querySelectorAll(".line .tx").forEach((tx) => {
        const fs = parseFloat(getComputedStyle(tx).fontSize);
        const w = tx.scrollWidth;
        if (w > maxW) tx.style.fontSize = Math.floor(fs * maxW / w) + "px";
      });
    },
    // Draw an SVG stroke on (arrows, route line).
    draw(tl, el, t, dur, ease = "power2.out") {
      const L = el.getTotalLength ? el.getTotalLength() : 1000;
      tl.fromTo(el, { strokeDasharray: L, strokeDashoffset: L }, { strokeDashoffset: 0, duration: dur, ease }, t);
    },
  };
  window.GBC = G;
})();
