# Entrepreneurship reel

A 36.1 second vertical reel (1080 × 1920, 30 frames a second) for VSO's Entrepreneurship course on the PMYP Digital Youth Hub. Cut to the project's own voiceover.

**Idea.** One small chai shop, lit by one bulb. In the first three seconds the whole shop is sucked into the bulb, and the glowing wire spells "idea". That is all she has left. The film is how she gets the shop back out: the market, the money, the plan, the practice. At the end the shutter comes down with the address on it, then starts to lift, so the film loops into its first frame.

## Files to use

| File | What it is |
|---|---|
| `renders/entrepreneurship-reel.mp4` | The reel, with voice, effects and a quiet strings-and-tabla bed |
| `renders/entrepreneurship-reel-no-music.mp4` | Same picture, voice and effects only. Use this one to add a trending track inside Instagram or TikTok |
| `renders/cover.jpg` | Cover, with the words inside the 3:4 crop of the profile grid |
| `renders/entrepreneurship-reel.srt` | Subtitles |
| `caption.md` | Caption, alt text, and what to check before posting |
| `transcript.md` | The words, with times |
| `credits.txt` | Fonts, logos, sound. No music credit is needed |

## Change something

1. **Words on screen:** edit `src/words.py`. The number after each word is the second it is spoken in the original recording.
2. **Check nothing touches:** `python tools/check.py`. It must say `pairs too close: 0`.
3. **Look at single frames:** `python tools/render3d.py 30 4 out/p 40 300 900`, then `python tools/comp.py out/p still out 40 300 900`.
4. **Render the picture:** `python tools/render3d.py 67 8 out/f 0-1083`. About two hours on four cores. It skips frames already in `out/f`, so delete the ones you changed. Changing words does not need this step, only the next one.
5. **Finish and join:** `tools/build.sh`. It adds the lettering and the sound and writes both MP4s.
6. **Address or logos on the shutter:** edit `tools/shutter.py`, run it, then render frames 955 to 1082 again.

| Film time | Scene | In `src/scenes.py` |
|---|---|---|
| 0:00–0:09 | The shop, the bulb, the chalk shop she dreams of | A |
| 0:09–0:11 | Market | B |
| 0:11–0:12 | Finances | C |
| 0:12–0:15 | The plan, and a shop that lasts | D |
| 0:15–0:17 | Most people, and their ideas going out | E |
| 0:17–0:20 | VSO's Entrepreneurship course | F |
| 0:20–0:23 | Spotting an opportunity | G |
| 0:23–0:26 | Market research; financial planning | H, I |
| 0:26–0:29 | Practical skills | J |
| 0:29–0:36 | The shop comes back; sign up | K |

Needs: Python 3.13 with `bpy` 5.x, numpy, scipy, opencv, skia-python, uharfbuzz and fonttools; ffmpeg.
