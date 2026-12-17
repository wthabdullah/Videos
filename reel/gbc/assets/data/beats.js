/* Single source of timing. All times are absolute reel seconds (voiceover file time minus 0.35 s).
   BG_TEST: the background test window, reel 1.71 to 4.71, plus an oat still for the ink-blend check. */
window.BEATS = {
  fps: 30,
  // Sheets: which plate the background shows from each time on.
  sheets: [
    { t: 0, sheet: "plum" },
    { t: 4.85, sheet: "oat" }, // background test only: hard switch for the multiply still
  ],
  // Every Press that dents the sheet. x is the left axis (English) or the right axis (Urdu, align: "right").
  // baseline is the text baseline in canvas px. depth in height units (0 to 1).
  presses: [
    { id: "soch", t: 2.05, until: 4.70, text: "سوچ", font: "Noto Nastaliq Urdu", weight: 700, stretch: "normal",
      size: 200, x: 984, align: "right", baseline: 780, rtl: true, depth: 0.12, color: "#F6F1E9" },
    { id: "one", t: 3.16, until: 4.70, text: "ONE", font: "Archivo GBC", weight: 900, stretch: "condensed",
      size: 330, ink: 520, x: 96, align: "left", baseline: 1240, rtl: false, depth: 0.18, color: "#F6F1E9" },
    { id: "problem", t: 4.86, until: 6.0, text: "PROBLEM", font: "Archivo GBC", weight: 900, stretch: "condensed",
      size: 250, ink: 800, x: 96, align: "left", baseline: 820, rtl: false, depth: 0.12, color: "#5D164D" },
  ],
};
