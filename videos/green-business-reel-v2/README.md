# Green Business Course reel, v2

36 s, 1080x1920, 30 fps. Hook D ("Pick only one."). Rebuilt from `reel/gbc` on `claude/jolly-knuth-jbl3ws`, same voiceover.

    python3 tools/build.py          # scenes, captions, camera -> index.html
    python3 tools/mix.py            # voice, music, effects -> assets/audio/mix.wav
    node tools/render.js            # full video, about 2 minutes
    node tools/render.js 1.5 31.5   # stills at those seconds, in /tmp/gbc-stills

Change words and their times in `CAPS` at the top of `tools/build.py`.
Never put a clip-path or `overflow: hidden` on Urdu text: it cuts the dandi off the kaaf.
`credits.txt` has the music line for the caption and the checks to do before posting.
