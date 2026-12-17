/* Single source of timing, written by tools/build.py. Reel seconds = voiceover file seconds - 0.35. */
window.BEATS = {
 "fps": 30,
 "hook": "A",
 "sheets": [
  {
   "t": 0,
   "sheet": "plum"
  },
  {
   "t": 7.8667,
   "sheet": "oat"
  },
  {
   "t": 27.7467,
   "sheet": "plum"
  }
 ],
 "pulls": [
  {
   "t": 7.4,
   "frames": 14,
   "to": "oat",
   "out": "brand",
   "in": "stamps"
  },
  {
   "t": 27.28,
   "frames": 14,
   "to": "plum",
   "out": "board",
   "in": "best"
  }
 ],
 "presses": [
  {
   "id": "one",
   "t": 3.2,
   "until": 3.92,
   "text": "ONE",
   "font": "Archivo GBC",
   "weight": 900,
   "stretch": "condensed",
   "size": 300,
   "ink": 440,
   "x": 96,
   "align": "left",
   "baseline": 1236,
   "rtl": false,
   "depth": 0.18,
   "color": "#EE842A",
   "tex": "ink-orange",
   "out": 4
  },
  {
   "id": "soch",
   "t": 6.53,
   "until": 7.8667,
   "cut": true,
   "text": "سوچ",
   "font": "Noto Nastaliq Urdu",
   "weight": 700,
   "stretch": "normal",
   "size": 190,
   "axis": 984,
   "after": [
    {
     "text": "اسی",
     "size": 110
    }
   ],
   "gap": 30,
   "align": "right",
   "baseline": 1200,
   "rtl": true,
   "depth": 0.12,
   "color": "#F6F1E9",
   "tex": "ink-cream"
  },
  {
   "id": "problem",
   "t": 13.69,
   "until": 15.1,
   "text": "PROBLEM",
   "font": "Archivo GBC",
   "weight": 900,
   "stretch": "condensed",
   "size": 300,
   "ink": 800,
   "x": 96,
   "align": "left",
   "baseline": 700,
   "rtl": false,
   "depth": 0.07,
   "color": "#5D164D",
   "tex": "ink-plum",
   "out": 4
  },
  {
   "id": "solution",
   "t": 16.01,
   "until": 17.08,
   "text": "SOLUTION",
   "font": "Archivo GBC",
   "weight": 900,
   "stretch": "condensed",
   "size": 300,
   "ink": 840,
   "x": 96,
   "align": "left",
   "baseline": 700,
   "rtl": false,
   "depth": 0.07,
   "color": "#5D164D",
   "tex": "ink-plum",
   "out": 4
  },
  {
   "id": "business",
   "t": 19.49,
   "until": 19.92,
   "text": "BUSINESS",
   "font": "Archivo GBC",
   "weight": 900,
   "stretch": "condensed",
   "size": 300,
   "ink": 840,
   "x": 96,
   "align": "left",
   "baseline": 700,
   "rtl": false,
   "depth": 0.07,
   "color": "#5D164D",
   "tex": "ink-plum",
   "out": 4
  },
  {
   "id": "free",
   "t": 31.41,
   "until": 32.46,
   "text": "FREE",
   "font": "Archivo GBC",
   "weight": 900,
   "stretch": "condensed",
   "size": 300,
   "ink": 760,
   "x": 96,
   "align": "left",
   "baseline": 1110,
   "rtl": false,
   "depth": 0.18,
   "color": "#EE842A",
   "tex": "ink-orange",
   "out": 1
  },
  {
   "id": "signup",
   "t": 32.47,
   "until": 36.55,
   "text": "SIGN UP",
   "font": "Archivo GBC",
   "weight": 900,
   "stretch": "condensed",
   "size": 300,
   "ink": 700,
   "x": 96,
   "align": "left",
   "baseline": 560,
   "rtl": false,
   "depth": 0.14,
   "color": "#EE842A",
   "tex": "ink-orange",
   "out": 8
  }
 ]
};
