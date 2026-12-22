# reel-kit: VSO Pakistan course reels

A kit for making 9:16 reels from a voiceover, in the style of the Green Business Course and Life Skills Training reels,
with five looks so they do not all come out the same. Built on HyperFrames (HTML + GSAP, rendered to MP4).

## 1. Start a reel

```bash
python3 reel-kit/tools/new_reel.py <slug> <voiceover file> --title "Course name" [--look notebook]
```

The voiceover can be a phone video; only its sound is used. You get `videos/<slug>/` with:

| File | What it is |
|---|---|
| `index.html` | the reel. Starts as a working demo with `TODO` lines |
| `words.txt` | every word with its time in reel seconds. Put beats on these |
| `transcript.md` | the transcript in lines. Have an Urdu reader check it |
| `sound.json` | music and sound effects, as a list |
| `reel.json` | slug, look, where the voice was trimmed |
| `assets/audio/vo.wav`, `mix.wav` | the cleaned voice and the mixed soundtrack |

With no `--look`, it picks the look used least across `videos/*/reel.json`, so consecutive reels differ.

## 2. The looks

Set on `#root` in index.html: `data-look="press"`. Colours, faces, page transitions and signature moves all follow.
Compare them: `python3 reel-kit/tools/sample_looks.py` writes `reel-kit/looks.jpg`.

| Look | Pages | Type | Transition | Signature move |
|---|---|---|---|---|
| press | plum and oat paper | Archivo condensed, ink texture; Nastaliq | sheet pulled in from the left | words pressed in, lines printed |
| notebook | ruled sheet, magenta | Fraunces; Gulzar | page turns away | written on, highlighter swipe |
| poster | flat orange, plum | Archivo wide caps; Lalezar | solid bar wipe, hard cut | slam (scale 1.25 to 1) |
| kraft | kraft paper, oat | Baloo Bhaijaan 2 on torn strips | sheet drops in and settles | stuck on with a small tilt |
| chalk | dark board | Archivo, chalky texture; Naskh | duster erases the board | slow write-on |

Match the look to the course. Something practical and hands-on suits kraft; a study course suits notebook; an urgent
call to action suits poster.

## 3. Build it

All motion goes through `lib/reel.js`, so it follows the look:

```js
const R = Reel.init(tl);
R.cap("#line", t, rtl);      // caption reveal (pass true for Urdu)
R.hero("#word", t);           // the look's signature entrance
R.items(["#t0", "#t1"], [t0, t1]);
R.transition("#pA", "#pB", t);
R.leave([...], t);  R.stamp("#s", t);  R.printDown("#card", t);
```

Steps:
1. Read `words.txt` and find the turn in the script (usually "lekin" or "magar"). The hook lives in the first 3 to 4 seconds.
2. Write the hook idea in one sentence before writing code. Give each reel its own hook: an object (the book with
   the missing page in Life Skills), a reveal, a reversal. The demo hook in the template is a placeholder.
3. Set the times in `T` and replace each `TODO`.
4. Put sound effects on the beats in `sound.json`. Transitions: `swoosh` for pull, turn and drop; `thump` for poster
   bars; `chalk` for the chalk erase.
5. `npx --yes hyperframes@0.10.46 snapshot --at 1,3,5` and look at the frames.
6. Render: `bash reel-kit/tools/render.sh videos/<slug>` (or `... draft` for a quick pass). Read `renders/<slug>-proof.jpg`.

## 4. Checklist before anyone sees it

- [ ] Urdu: every line read by an Urdu reader. Check the tall strokes (the kaf dandi in کچھ, گ, ک) are not cut off at
      the top. Textured Urdu (`.ur.tex`) has 120 px padding for this; keep it.
- [ ] Urdu says what the voice says. Whisper writes some words oddly (it gave اسی لئے for اس لیے).
- [ ] No `<video>` inside a timed wrapper. Pages are untimed divs shown by GSAP.
- [ ] Nothing important in the right-hand 150 px or bottom 400 px (TikTok and Instagram buttons cover them).
- [ ] Loudness about -14 LUFS, true peak under -2 dBTP (render.sh reports both).
- [ ] Claims: no figure, date, URL or partner logo that has not been checked. Mark anything unchecked [verify] in
      `credits.txt` and clear it before posting. Do not say "free" unless the course page says so.
- [ ] Music credit line in the post caption.

## 5. Kit layout

```
reel-kit/
  lib/        fonts.css reel.css looks.css motion.js reel.js icons.js sampler.html
  template/   index.html (demo), vendor/gsap, HyperFrames project files
  assets/     fonts tex logos footage sfx music
  tools/      new_reel.py mix.py render.sh sample_looks.py bake_textures.py
```

Projects get their own copy of `lib/` and the assets, so a later change to the kit does not alter a reel already made.
To add an icon, add a mark to `lib/icons.js`. To add a look, add a block to `lib/looks.css` and an entry in `STYLE` in
`lib/reel.js`.

Needs: ffmpeg, Node (npx), Python with numpy, Pillow and faster-whisper. The first transcription downloads the
Whisper model from huggingface.co.
