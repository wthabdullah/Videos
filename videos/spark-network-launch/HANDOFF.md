# SPARK launch video: handoff

Five-minute silent video for the launch of SPARK, built for a 32.6 × 8.1 ft LED wall.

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
| Render the full-quality master (use this one) | `npm run render:master` |
| Render a standard MP4 | `npx --yes hyperframes@0.8.82 render -f 30 -q high -o renders/spark-launch-3840x954.mp4` |

The render took 14 minutes on a 4-core cloud machine. A laptop may take longer. For a quick test, add `-q draft`.

**Highest quality master: `npm run render:master`.** This is the one to give the screen supplier. The standard render passes every frame through a JPEG at quality 80, which softens text and bands gradients on a big wall. `scripts/render-master.mjs` installs HyperFrames 0.8.82 into this folder, patches it to capture lossless PNG frames instead, and renders at CRF 10 to `renders/spark-launch-3840x954-master.mp4`. Expect about 630 MB and 40 minutes or more (37 minutes on a 4-core cloud machine). It works on Windows, macOS and Linux.

`npm run check` reports about 80 "content_overlap" errors in the opening (A), the global section (C), the Pakistan section (D) and the close (G). These are false alarms. In those scenes several lines share one spot on screen and take turns: each waits hidden inside its mask until the one before has gone. The checker counts the hidden words as overlapping. Snapshots confirm nothing overlaps on screen.

It also gives three kinds of warning that can be ignored:

| Warning | Why it is safe |
|---|---|
| Contrast below 3:1 on "Same spark." | If it appears, it was measured while the words were still rising in. Settled, it is orange on plum and reads clearly. |
| `container_overflow` on the polaroids in the global section | The photo is slightly larger than its frame on purpose, so it can drift inside it. The frame crops it. |
| File too large / nested structure / duplicate media | Advice about how the file is organised, not faults in the picture. |

Treat any other error as real.

---

## 3. Files

| Path | What it is |
|---|---|
| `scripts/make-1080p.mjs` | 1920 × 1080 letterboxed copy of the master (`npm run make:1080p`) |
| `scripts/render-master.mjs` | Full-quality render: lossless capture, CRF 10 (`npm run render:master`) |
| `index.html` | The whole video: layout (CSS), on-screen text (HTML) and all timing (JavaScript at the bottom) |
| `shot-plan.json` | Scene list with times and text |
| `assets/photos/` | `p14.jpg`: Pakistan national group. `pk-*.jpg`: Pakistan volunteers, used for the district and provincial tiers. `p1`–`p11`: global meetings (`p11` is Sierra Leone). |
| `assets/booklet/page-1.jpg` … `page-8.jpg` | Waste to Wealth booklet pages, rendered from the PDF |
| `assets/brand/logo-light.png` | VSO "Volunteers spark others" logo, cut out for dark and magenta backgrounds |
| `assets/brand/logo-tile.png`, `poster5–8.jpg` | Brand reference only. Not used in the video. |
| `vendor/gsap.min.js` | GSAP animation library, loaded locally so the render needs no internet |
| `assets/fonts/` | Bricolage Grotesque (the booklet's typeface) and Caveat (handwritten line) |
| `renders/spark-launch-repo.mp4` | Compressed copy of the finished video |

The full-quality render (about 560 MB) is not in Git because they are over GitHub's 100 MB limit. Re-render locally to get them back.

---

## 4. Scene map

The video runs from local to global: districts, then Pakistan's three tiers, then the world, then a graphic that climbs from district to global.

In `index.html` the scenes are still written in their old order (A, B, C, D, E, F, G) and each is moved to its slot by one line, `OFF = ...;`, at the top of its script block. Times inside a block are in the scene's own frame; add `OFF` to get the real second.

| Plays | Scene | On screen | HTML line | JS line | OFF |
|---|---|---|---|---|---|
| 0:00–0:24 | A Opening | One spark; "It starts with one person." / "Then someone joins in." / "That is how a network grows." | 123 | 321 | 0 |
| 0:24–0:46 | B Title | "Launching SPARK" / "A global network of volunteers." / rotating logo badge | 132 | 389 | 0 |
| 0:46–1:57 | E On the ground | "District groups are running Waste to Wealth"; booklet pages fan out; count to 19 districts | 176 | 520 | −122.2 |
| 1:57–3:02 | D Pakistan | 1 District groups, 2 Provincial groups, 3 National group, each with photos | 154 | 489 | +14 |
| 3:02–3:59 | C Global | Polaroids drifting; "Volunteers are already connecting." / "Across 19 countries." / "Different places. Same spark." | 142 | 418 | +136.2 |
| 3:59–4:32 | F District to global | Four photo circles growing left to right, a spark travelling between them; the last label reads "Global: 19 countries"; then "One network. Every contribution matters." | 191 | 584 | 0 |
| 4:32–5:00 | G Close | "The world needs your spark." / "Be part of SPARK. Join in." then logo and #PassTheSpark | 204 | 642 | 0 |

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
2. Global strip: edit `photosC` (around line 429). `w` is the display width in px at a fixed height of 520.
3. Pakistan tiers: change the `src` in the tier HTML (around line 160). Each tier holds one or two polaroids.
4. District-to-global circles: edit the `N` list (around line 590). `pos` sets which part of the photo shows in the circle.

### Change the screen size

**1920 × 1080 (16:9).** This video is 4:1, so it cannot fill a 16:9 frame as it is laid out. You have two routes:

1. **Letterbox (ready now).** Run `npm run render:master`, then `npm run make:1080p`. You get `renders/spark-launch-1920x1080-letterbox.mp4`: the whole video at 1920 × 478 in the middle, with plum bars above and below. Nothing is cropped and nothing is re-laid out. The smallest text (the tier headings, "A global network of volunteers.") ends up about 40 px tall, which is fine on a projector or TV.
2. **True 16:9 layout (a redesign).** Every element is placed in pixels for a 3840 × 954 stage. To fill 1920 × 1080 you change `3840`/`954` in the `<meta>` tag, the `html, body` and `#stage` CSS, `data-width`/`data-height` on `#stage`, and `W`/`H` at the top of the script. Then you re-place each scene: the text sizes, the polaroid and booklet positions, the tier columns, the four circles in the district-to-global graphic and the torn-edge wipes. Expect a day's work. Snapshot every scene before you render.

**Another wall size.** If the LED supplier gives a different 4:1-ish pixel size, the simplest route is to let them scale the master. A native re-render means the same size changes as route 2 above.

### Change timing
Every movement is placed at a second in its scene's own frame (the last number in each `tl.fromTo(...)` or `rise(...)` call). To lengthen a scene, stretch its times, then change the `OFF` of every scene that plays after it by the same amount. Each scene ends with a `wipe(...)` that names the next scene to show; if you reorder scenes, change those too.

---

## 6. Still open

1. **Exact LED pixel size.** Ask the screen supplier. Built at 3840 × 954 as a stand-in.
2. **Photos per tier.** District = tree planting and wheelchair walk; provincial = food distribution and the woman with the crutch. Confirmed.
3. **Two 19s.** 19 Waste to Wealth districts and 19 countries, both confirmed. Neither number appears without its noun, so viewers don't merge them. Keep it that way if you edit.
4. **Invite line.** "Be part of SPARK. Join in." No link or QR code, by choice.
5. **Booklet photos.** The pages appear as objects only, but the cover photo and small inside photos are printed on them, so they show. If that is too much, shrink the pages or blur them.
6. **My wording.** "Each tier connects to the next" is mine, not from a source.
7. **Unused photos.** The classroom and children's photos in the second batch are not used: this video is about volunteers.
8. **Music.** None. The pace is even, so any calm track of 5 minutes or more fits.
