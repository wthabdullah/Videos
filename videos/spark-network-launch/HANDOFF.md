# SPARK Network launch video: handoff

Five-minute silent video for the launch of the SPARK Network, built for a 32.6 × 8.1 ft LED wall.

| Item | Value |
|---|---|
| Canvas | 3840 × 954 px (same 4:1 shape as the wall) |
| Length | 5:00 exactly, 30 fps, 9,000 frames |
| Audio | None. Add music in an editor. |
| Tool | HyperFrames 0.8.82 (HTML + GSAP, rendered with headless Chrome and FFmpeg) |
| Branch | `claude/brave-bell-rfdril` on `github.com/wthabdullah/Videos` |

---

## 1. Get it onto your computer

You need **Git**, **Node.js 22 or newer** and **FFmpeg**.

1. Clone and switch to the branch:

   ```bash
   git clone https://github.com/wthabdullah/Videos.git
   ```

   ```bash
   cd Videos
   ```

   ```bash
   git checkout claude/brave-bell-rfdril
   ```

2. Go into the project:

   ```bash
   cd videos/spark-network-launch
   ```

3. Check your setup. HyperFrames downloads itself the first time; this also tells you if Chrome or FFmpeg is missing:

   ```bash
   npx --yes hyperframes@0.8.82 doctor
   ```

If you use Claude Code on your desktop, open the `Videos` folder in it and say: "Read videos/spark-network-launch/HANDOFF.md and continue from there."

---

## 2. Everyday commands

Run these from `videos/spark-network-launch`.

| To do this | Run |
|---|---|
| Watch it in a browser and scrub the timeline | `npm run dev` |
| Check for errors after an edit | `npm run check` |
| Grab still frames at chosen seconds | `npx --yes hyperframes@0.8.82 snapshot --at 30,120,290 --no-end` |
| Render the full MP4 | `npx --yes hyperframes@0.8.82 render -f 30 -q high -o renders/spark-network-launch-3840x954.mp4` |

The render took 14 minutes on a 4-core cloud machine. A laptop may take longer. For a quick test, add `-q draft`.

`npm run check` reports about 80 "content_overlap" errors in the opening (A), the global section (C) and the Pakistan section (D). These are false alarms. In those scenes several lines share one spot on screen and take turns: each waits hidden inside its mask until the one before has gone. The checker counts the hidden words as overlapping. Snapshots confirm nothing overlaps on screen.

It also gives three kinds of warning that can be ignored:

| Warning | Why it is safe |
|---|---|
| Contrast 2.34:1 at about 83 s | Measured while "Same spark." is still rising in. Once settled it is orange on plum and reads clearly. |
| `container_overflow` on the polaroids, 50–83 s | The photo is slightly larger than its frame on purpose, so it can drift inside it. The frame crops it. |
| File too large / nested structure / duplicate media | Advice about how the file is organised, not faults in the picture. |

Treat any other error as real.

---

## 3. Files

| Path | What it is |
|---|---|
| `index.html` | The whole video: layout (CSS), on-screen text (HTML) and all timing (JavaScript at the bottom) |
| `shot-plan.json` | Scene list with times and text |
| `assets/photos/` | Meeting photos. `p14.jpg` is the Pakistan national group. The rest are global. |
| `assets/booklet/page-1.jpg` … `page-8.jpg` | Waste to Wealth booklet pages, rendered from the PDF |
| `assets/brand/logo-light.png` | VSO "Volunteers spark others" logo, cut out for dark and magenta backgrounds |
| `assets/fonts/` | Bricolage Grotesque (the booklet's typeface) and Caveat (handwritten line) |
| `renders/spark-network-launch-repo.mp4` | Compressed copy of the finished video (62 MB) |

The full-quality renders (560 MB master, 151 MB share copy) are not in Git because they are over GitHub's 100 MB limit. Re-render locally to get them back.

---

## 4. Scene map

Line numbers are for `index.html` as committed. The HTML block holds the words; the JavaScript block holds the timing and motion.

| Time | Scene | On screen | HTML line | JS line |
|---|---|---|---|---|
| 0:00–0:24 | A Opening | One spark; "It starts with one person." / "Then someone joins in." / "That is how a network grows." | 117 | 305 |
| 0:24–0:46 | B Title | NOW LAUNCHING / SPARK Network / A global network of volunteers. / rotating logo badge | 126 | 373 |
| 0:46–1:43 | C Global | Six polaroids drifting; "Volunteers are already meeting." / "In halls, meeting rooms and streets." / "Different places. Same spark." | 137 | 403 |
| 1:43–2:48 | D Pakistan | 1 National group (photo), 2 Provincial groups (rings), 3 District groups (19 sparks) | 149 | 473 |
| 2:48–3:59 | E On the ground | "District groups are running Waste to Wealth"; booklet pages fan out; count to 19 | 171 | 537 |
| 3:59–4:32 | F One network | "Global. National. Provincial. District." then "One network. Every contribution matters." over a photo strip | 186 | 600 |
| 4:32–5:00 | G Close | "The world needs your spark." then logo and #PassTheSpark | 196 | 622 |

---

## 5. Common changes

### Change a line of text
1. Find the line in the HTML block (section 4 gives line numbers) and edit the words.
2. Keep each line roughly the same length. Lines are sized to fit 3840 px; a much longer line will run off the wall.
3. Run `npm run check`, then snapshot that second to confirm it fits.

### Change colours
All colours are set once at the top of `index.html` under `:root` (line 10):

| Name | Hex | Use |
|---|---|---|
| `--plum` | `#5d164d` | Booklet plum, main dark background |
| `--orange` | `#ee842a` | Booklet orange, on dark backgrounds |
| `--ink-orange` | `#bf5a10` | Deeper orange, for text on cream (easier to read) |
| `--cream` | `#f6f1e9` | Booklet paper |
| `--magenta` | `#ab208f` | VSO Spark brand, closing scene only |
| `--peach` | `#ffb36e` | Orange text on magenta |

### Swap or add a photo
1. Put the JPG in `assets/photos/`.
2. Global strip: edit `photosC` (around line 413). `w` is the display width in px at a fixed height of 520.
3. Closing photo strip: edit `fset` (around line 602).

### Change the screen size
If the supplier gives a different pixel size, the cleanest route is to let them scale this file. A native re-render means changing `3840` and `954` in the `<meta>` tag, the `html, body` and `#stage` CSS, the `data-width` / `data-height` attributes, and `W` / `H` in the script, then re-checking every scene, because the layout is placed in pixels.

### Change timing
Every movement is placed at an absolute second (the last number in each `tl.fromTo(...)` or `rise(...)` call). If you lengthen one scene, shift every later time by the same amount, including the `wipe(...)` calls that move between scenes.

---

## 6. Still open

1. **Exact LED pixel size.** Ask the screen supplier. Built at 3840 × 954 as a stand-in.
2. **Provincial groups.** Drawn as rings with no count because the number wasn't given. Add the number if you want it shown.
3. **District tier shows 19 sparks.** This assumes the district groups are the 19 Waste to Wealth districts. Change it if there are others.
4. **Booklet photos.** The pages appear as objects only, but the cover photo and small inside photos are printed on them, so they show. If that is too much, shrink the pages or blur them.
5. **My wording.** "Closer to home at every tier" and "In halls, meeting rooms and streets" are mine, not from a source. Check they sit right with the team.
6. **Music.** None. The pace is even, so any calm track of 5 minutes or more fits.
