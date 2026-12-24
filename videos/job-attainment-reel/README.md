# Job Attainment reel

A 35.6 second vertical reel (1080 × 1920, 60 frames a second) for the Job Attainment course on the PMYP Digital Youth Hub. Cut to the project's own Urdu voiceover.

**Idea.** Same paper, better fold. CVs folded any old way crash into the inside of the viewer's screen and nothing comes back. The same sheet, folded along the right lines, flies. Everything on screen is paper, and the key words stand up on the page as they are spoken.

## Files to use

| File | What it is |
|---|---|
| `renders/job-attainment-reel.mp4` | The reel, with voice, paper sounds and a quiet beat |
| `renders/job-attainment-reel-no-beat.mp4` | Same picture, voice and paper sounds only. Use this one if you want to add a trending track inside Instagram or TikTok |
| `renders/cover.jpg` | Cover, with the words inside the 3:4 crop of the profile grid |
| `renders/job-attainment-reel.srt` | Urdu subtitles |
| `caption.md` | Caption, alt text, and what to check before posting |
| `transcript.md` | The words, with times |
| `credits.txt` | Sounds, fonts and logos. No music credit is needed |

## Change something

1. Words on screen: find the scene in `src/` (table below) and edit the text. The number after each word is the moment it is spoken, in seconds of the original recording.
2. Run `node tools/check.mjs`. It goes through the film and lists any words that touch or sit closer than 18 px, including words still moving and words printed on the paper. It must say `TOO CLOSE 0` and `OVERLAPS 0`.
   Then run `node tools/check.mjs pops`. It follows every object and lists anything that appears, vanishes or leaps in a single frame inside the picture. Letters landing, impacts, and an old scene being cleared once the new sheet covers it are normal; an object turning up from nowhere is not.
3. Look at single frames: `tools/shots.sh out/stills 1.3 12.9 34` (film seconds), then open `out/stills/sheet.png`.
4. Clear `out/chunks`, then run `tools/build.sh`. A full render takes about 50 minutes on four cores and 16 GB of memory, and picks up where it stopped. If you only changed one scene, delete just its pieces: `c0024.mkv` holds the half second that starts at film time 12.0.
5. Sound only: `python3 tools/mix.py`, then `tools/build.sh mux`.

| Film time | Scene | File |
|---|---|---|
| 0:00–0:03 | CVs hit the glass, no reply | `src/hook.js` |
| 0:03–0:10 | The skills are fine, the method is not; the clean fold; VSO | `src/turn.js` |
| 0:10–0:14 | Job Attainment; strengths | `src/find.js` |
| 0:14–0:21 | Job portals; a CV for each job, cover letter; STAR | `src/work.js` |
| 0:21–0:25 | Workplace conduct; professional branding | `src/people.js` |
| 0:25–0:36 | Job hunting is a skill; sign up | `src/end.js` |

The portal's name is one word in `src/work.js` (`'Job Portal'`).

Needs: Node with Playwright and Chromium, ffmpeg, Python 3 with numpy.
