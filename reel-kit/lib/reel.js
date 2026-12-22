/* Motion for every look. Needs gsap and motion.js (eases, hash) loaded first.
   const R = Reel.init(tl);   then R.cap / R.hero / R.leave / R.stamp / R.tiles / R.transition / R.endCard ...
   The look comes from #root[data-look]. Each look has its own transition and signature entrance, so two reels
   built from the same template still move differently. Everything is a pure function of time (seek-safe). */
(function () {
  const M = window.MOTION, F = 1 / 30;
  const $ = (s) => (typeof s === "string" ? document.querySelector(s) : s);
  const all = (x) => (Array.isArray(x) ? x : [x]).map($);

  // Urdu faces differ in size at the same px; scale every .ur so a 100px line looks alike in every look.
  const UR_SCALE = { press: 1, notebook: 1.12, poster: 1.18, kraft: 1.08, chalk: 1.16 };
  // Caption reveal length (frames) and the signature for heroes.
  const STYLE = {
    press:    { capFrames: 12, hero: "press",  transition: "pull" },
    notebook: { capFrames: 16, hero: "write",  transition: "turn" },
    poster:   { capFrames: 6,  hero: "slam",   transition: "bar" },
    kraft:    { capFrames: 10, hero: "stick",  transition: "drop" },
    chalk:    { capFrames: 20, hero: "chalk",  transition: "erase" },
  };

  function init(tl) {
    const root = document.getElementById("root");
    const look = root.dataset.look || "press";
    const S = STYLE[look] || STYLE.press;

    const R = {
      look, F, tl,

      /* ---- layout helpers, call once fonts are loaded ---- */
      fit(maxW = 888) {
        // Heroes and tile labels shrink to fit; never grow.
        document.querySelectorAll(".hero").forEach((el) => {
          const w = el.scrollWidth, fs = parseFloat(getComputedStyle(el).fontSize);
          const lim = parseFloat(el.dataset.max || maxW);
          if (w > lim) el.style.fontSize = Math.floor(fs * lim / w) + "px";
        });
        document.querySelectorAll(".tile .lab").forEach((el) => {
          const lim = 680, w = el.scrollWidth, fs = parseFloat(getComputedStyle(el).fontSize);
          if (w > lim) el.style.fontSize = Math.floor(fs * lim / w) + "px";
        });
        const k = UR_SCALE[look] || 1;
        document.querySelectorAll(".ur, .stamp .w").forEach((el) => {
          if (el.dataset.scaled) return;
          el.style.fontSize = parseFloat(getComputedStyle(el).fontSize) * k + "px"; el.dataset.scaled = 1;
        });
        // Baloo's metric box is taller than its letters; on kraft strips the letters fit, the metric box does not.
        if (look === "kraft") document.querySelectorAll(".hero").forEach((el) => el.setAttribute("data-layout-allow-overflow", ""));
        // Urdu lines shrink to fit too (padding on .ur.tex counted in).
        document.querySelectorAll(".ur").forEach((el) => {
          const cs = getComputedStyle(el), pad = parseFloat(cs.paddingLeft) + parseFloat(cs.paddingRight);
          const lim = parseFloat(el.dataset.max || maxW) + pad, w = el.scrollWidth, fs = parseFloat(cs.fontSize);
          if (w > lim) el.style.fontSize = Math.floor(fs * (lim - pad) / (w - pad)) + "px";
        });
      },
      // Put b to the left of a on the same Urdu line (for two words pressed separately).
      besideRtl(a, b, gap = 30) { a = $(a); b = $(b); b.style.right = parseFloat(getComputedStyle(a).right) + a.getBoundingClientRect().width - 60 + gap + "px"; },

      /* ---- entrances ---- */
      // A caption line: revealed in reading direction. The mask is removed once it has landed, so no stroke is cut.
      cap(el, t, rtl = false, frames = S.capFrames) {
        el = $(el);
        if (look === "poster") { R.slam(el, t, 1.08); return; }
        M.print(tl, el, t, rtl, frames);
        tl.set(el, { clipPath: "none" }, t + frames * F);
        if (look === "chalk") tl.fromTo(el, { filter: "blur(1.2px)" }, { filter: "blur(0px)", duration: frames * F, ease: "none" }, t);
      },
      // A hero word in the look's signature move.
      hero(el, t, rtl = false) {
        el = $(el);
        switch (S.hero) {
          case "press": M.press(tl, el, t); break;
          case "slam": R.slam(el, t, 1.28); break;
          case "stick": R.stick(el, t); break;
          case "chalk": R.cap(el, t, rtl, 18); break;
          case "write":
            R.cap(el, t, rtl, 12);
            if (el.classList.contains("c2")) tl.fromTo(el, { "--hl": "0%" }, { "--hl": "100%", duration: 10 * F, ease: M.entrance }, t + 8 * F);
            break;
        }
      },
      slam(el, t, from = 1.25) {
        el = $(el);
        tl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: F, ease: "none" }, t);
        tl.fromTo(el, { scale: from }, { scale: 1, duration: 4 * F, ease: M.entrance }, t);
      },
      stick(el, t) {
        el = $(el);
        const r = (M.hash(Math.round(t * 30)) - 0.5) * 3;
        tl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: 2 * F, ease: "none" }, t);
        tl.fromTo(el, { y: -36, rotation: r - 4, scale: 1.06 }, { y: 0, rotation: r, scale: 1, duration: 7 * F, ease: M.entrance }, t);
      },
      stamp(el, t) { el = $(el); tl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: F, ease: "none" }, t); tl.fromTo(el, { scale: 1.35 }, { scale: 1, duration: 4 * F, ease: M.entrance }, t); },
      printDown(el, t, frames = 14) {
        el = $(el); tl.set(el, { opacity: 1 }, t);
        if (look === "kraft") { R.stick(el, t); return; }
        if (look === "poster") { R.slam(el, t, 1.06); return; }
        M.printDown(tl, el, t, frames);
      },
      // Items stamped one per beat (tiles, icons).
      items(els, times) { all(els).forEach((el, i) => (look === "kraft" ? R.stick(el, times[i]) : R.slam(el, times[i], look === "poster" ? 1.14 : 1.10))); },
      leave(els, t, frames = 4) { M.leave(tl, all(els), t, frames); },
      show(els, t) { tl.set(all(els), { autoAlpha: 1 }, t); },
      hide(els, t) { tl.set(all(els), { autoAlpha: 0 }, t); },

      /* ---- page transitions: the look's own ---- */
      // from/to are .page elements. The incoming page is hidden until its transition starts.
      transition(from, to, t) {
        from = $(from); to = $(to);
        const sh = to.querySelector(".page-shadow");
        switch (S.transition) {
          case "pull": {          // the new sheet slides in from the left, its shadow on the old one
            tl.set(to, { autoAlpha: 1, zIndex: 50 }, t);
            tl.fromTo(to, { x: -1320 }, { x: 0, duration: 14 * F, ease: M.move }, t);
            if (sh) tl.set(sh, { opacity: 0 }, t + 14 * F);
            tl.set(from, { autoAlpha: 0 }, t + 14 * F);
            return 14 * F;
          }
          case "turn": {          // the old page turns away over its left edge, the new one is underneath
            tl.set(to, { autoAlpha: 1, zIndex: 40 }, t); tl.set(from, { zIndex: 50, transformOrigin: "0% 50%" }, t);
            tl.fromTo(from, { transform: "perspective(2600px) rotateY(0deg)" }, { transform: "perspective(2600px) rotateY(-96deg)", duration: 16 * F, ease: M.move }, t);
            tl.set(from, { autoAlpha: 0 }, t + 16 * F);
            return 16 * F;
          }
          case "bar": {           // a solid bar wipes across; the cut happens under it
            const bar = document.querySelector(".wipe");
            tl.fromTo(bar, { x: 0 }, { x: 2700, duration: 12 * F, ease: M.move }, t);
            tl.set(to, { autoAlpha: 1, zIndex: 50 }, t + 6 * F); tl.set(from, { autoAlpha: 0 }, t + 6 * F);
            return 12 * F;
          }
          case "drop": {          // the new sheet drops in from above and settles
            tl.set(to, { autoAlpha: 1, zIndex: 50 }, t);
            tl.fromTo(to, { y: -2000, rotation: -3, transformOrigin: "50% 0%" }, { y: 0, rotation: 0, duration: 16 * F, ease: M.move }, t);
            tl.set(from, { autoAlpha: 0 }, t + 16 * F);
            return 16 * F;
          }
          case "erase": {         // a duster sweeps left to right, wiping the old board away
            const band = document.querySelector(".wipe");
            tl.set(to, { autoAlpha: 1, zIndex: 40 }, t); tl.set(from, { zIndex: 50 }, t);
            tl.fromTo(band, { x: 0 }, { x: 2900, duration: 18 * F, ease: "power1.inOut" }, t);
            tl.fromTo(from, { clipPath: "inset(0 0 0 0%)" }, { clipPath: "inset(0 0 0 100%)", duration: 18 * F, ease: "power1.inOut" }, t + 3 * F);
            tl.set(from, { autoAlpha: 0 }, t + 21 * F);
            return 21 * F;
          }
        }
      },

      /* ---- grain on twos ---- */
      grain() {
        const g = document.getElementById("grain"); if (!g) return;
        window.addEventListener("hf-seek", (e) => {
          const f = Math.round(e.detail.time * 30), k = Math.floor(f / 2);
          g.style.backgroundPosition = `${Math.floor(M.hash(k * 2 + 1) * 512)}px ${Math.floor(M.hash(k * 2 + 2) * 512)}px`;
        });
      },
    };
    return R;
  }
  window.Reel = { init, LOOKS: Object.keys(STYLE), STYLE };
})();
