"""Starts a new reel from a voiceover recording (any audio or video file).
Run:  python3 reel-kit/tools/new_reel.py <slug> <voiceover file> [--look press|notebook|poster|kraft|chalk]
                                          [--title "Course name"] [--lang ur|en|auto] [--no-transcribe]

What it does
  1. Makes videos/<slug>/ from reel-kit/template, with the kit's lib and assets copied in (projects stay self-contained).
  2. Takes the voice out of the file, trims the silence at both ends, high-passes and lightly compresses it -> assets/audio/vo.wav.
  3. Transcribes it with word timings (faster-whisper large-v3) -> transcript.json, words.txt, transcript.md.
     Reel time 0 is the trimmed voice's start, so the times in words.txt are the times to animate on.
  4. Picks a look: the one you name, or else the look used least so far across videos/*/reel.json (so reels vary).
  5. Writes sound.json (music bed and a starter set of effects) and mixes assets/audio/mix.wav.
Needs: ffmpeg, python packages faster-whisper and numpy; huggingface.co reachable the first time (model download)."""
import os, re, sys, json, shutil, subprocess, argparse

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(KIT)
LOOKS = ["press", "notebook", "poster", "kraft", "chalk"]
HF_VERSION = "0.10.46"

ap = argparse.ArgumentParser()
ap.add_argument("slug"); ap.add_argument("media")
ap.add_argument("--look", choices=LOOKS); ap.add_argument("--title", default="")
ap.add_argument("--lang", default="ur"); ap.add_argument("--no-transcribe", action="store_true")
ap.add_argument("--dest", default=os.path.join(REPO, "videos"))
a = ap.parse_args()

if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", a.slug): sys.exit("slug: lowercase letters, digits and hyphens only")
D = os.path.join(a.dest, a.slug)
if os.path.exists(D): sys.exit(f"{D} already exists: pick another slug")
if not os.path.exists(a.media): sys.exit(f"no such file: {a.media}")


def run(cmd, **kw): return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw)


# ---------------------------------------------------------------- look: named, or least used so far
def pick_look():
    used = {k: 0 for k in LOOKS}
    for d in os.listdir(a.dest) if os.path.isdir(a.dest) else []:
        p = os.path.join(a.dest, d, "reel.json")
        if os.path.exists(p):
            lk = json.load(open(p)).get("look")
            if lk in used: used[lk] += 1
    return min(LOOKS, key=lambda k: (used[k], LOOKS.index(k)))
look = a.look or pick_look()

# ---------------------------------------------------------------- voice: find the speech, trim, clean
dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.media]).stdout.strip())
sd = subprocess.run(["ffmpeg", "-hide_banner", "-i", a.media, "-vn", "-af", "silencedetect=n=-40dB:d=0.30", "-f", "null", "-"],
                    capture_output=True, text=True).stderr
starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", sd)]
ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", sd)]
onset = ends[0] if starts and starts[0] < 0.05 and ends else 0.0          # leading silence ends here
tail = starts[-1] if starts and (not ends or starts[-1] > ends[-1]) else dur  # trailing silence starts here
t0, t1 = max(0.0, onset - 0.25), min(dur, tail + 0.35)
voice_len = t1 - t0
DUR = round((voice_len + 3.6) * 2) / 2                                    # voice, then about 3.5 s of end card

# ---------------------------------------------------------------- project files
shutil.copytree(f"{KIT}/template", D, ignore=shutil.ignore_patterns("renders"))
os.makedirs(f"{D}/renders", exist_ok=True)
shutil.copytree(f"{KIT}/lib", f"{D}/lib", ignore=shutil.ignore_patterns("sampler.html"))
for sub in ("fonts", "tex", "logos", "footage"):
    shutil.copytree(f"{KIT}/assets/{sub}", f"{D}/assets/{sub}")
os.makedirs(f"{D}/assets/audio", exist_ok=True)
run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-to", f"{t1:.3f}", "-i", a.media, "-vn", "-ac", "1", "-ar", "48000",
     "-af", "highpass=f=70,acompressor=threshold=-24dB:ratio=2.5:attack=8:release=120:makeup=1", f"{D}/assets/audio/vo.wav"])

hub_t = 12.0                                   # the demo timeline's Hub moment; move it to "PMYP Digital Youth Hub" in words.txt
html = open(f"{D}/index.html").read()
for k, v in {"{{TITLE}}": a.title or a.slug, "{{LOOK}}": look, "{{DUR}}": f"{DUR:.2f}", "{{HUB_T}}": f"{hub_t:.2f}"}.items():
    html = html.replace(k, v)
open(f"{D}/index.html", "w").write(html)
json.dump({"name": a.slug, "private": True, "type": "module", "scripts": {
    "dev": f"npx --yes hyperframes@{HF_VERSION} preview", "check": f"npx --yes hyperframes@{HF_VERSION} check",
    "render": f"npx --yes hyperframes@{HF_VERSION} render"}}, open(f"{D}/package.json", "w"), indent=2)
json.dump({"id": a.slug, "name": a.slug}, open(f"{D}/meta.json", "w"), indent=2)
json.dump({"slug": a.slug, "title": a.title, "look": look, "source": os.path.basename(a.media),
           "trim_start": round(t0, 3), "trim_end": round(t1, 3), "duration": DUR}, open(f"{D}/reel.json", "w"), indent=2)
vend = max(0.5, voice_len)
json.dump({
    "duration": DUR,
    "music": {"file": "sounds-of-the-middle-east.mp3", "in": 126.435, "under_voice_db": 17,
              "ramps": [[round(vend, 2), round(vend + 0.5, 2), 0, 5]]},
    "sfx": [["thud", 0.0, -17]],
    "synth": [["swoosh", 3.95, -25, 0.55, 0.6], ["swoosh", 9.95, -25, 0.55, 0.6]],
    "_notes": "Put effects on the beats in index.html. sfx names: thud thud2 stamp pop slide scribble marker cloth. "
              "synth: flick turn tear swoosh chalk thump ([name, t, dB, ...args]). Transitions: swoosh for pull/turn/drop, "
              "thump for poster bars, chalk for chalk erase.",
}, open(f"{D}/sound.json", "w"), indent=2, ensure_ascii=False)

# ---------------------------------------------------------------- transcript with word timings
if not a.no_transcribe:
    import numpy as np
    from faster_whisper import WhisperModel
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{D}/assets/audio/vo.wav", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    print("transcribing (first run downloads the model) ...", flush=True)
    model = WhisperModel("large-v3", device="cpu", compute_type="int8")
    segs, info = model.transcribe(audio, language=None if a.lang == "auto" else a.lang, word_timestamps=True, beam_size=5)
    out = []
    for s in segs:
        out.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
                    "words": [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for w in s.words]})
    json.dump(out, open(f"{D}/transcript.json", "w"), ensure_ascii=False, indent=1)
    with open(f"{D}/words.txt", "w") as f:
        f.write("# reel seconds  word   (machine timings: +-0.1 s; check key beats against the waveform)\n")
        for s in out:
            for w in s["words"]: f.write(f"{w['s']:7.2f}  {w['w']}\n")
            f.write("\n")
    with open(f"{D}/transcript.md", "w") as f:
        f.write(f"# {a.title or a.slug}: voiceover transcript\n\nMachine transcription (Whisper large-v3, language {info.language}). "
                "Check every line with an Urdu reader before it goes on screen. Reel time = source time - "
                f"{t0:.2f} s.\n\n| Reel | Text |\n|---|---|\n")
        for s in out: f.write(f"| {int(s['start'] // 60)}:{s['start'] % 60:05.2f} | {s['text']} |\n")

subprocess.run([sys.executable, f"{KIT}/tools/mix.py", D], check=True)
print(f"""
new reel: {D}
  look      {look}   (change data-look on #root in index.html to switch)
  voice     {voice_len:.1f} s, trimmed from {t0:.2f}-{t1:.2f} s of the source; reel {DUR:.1f} s
  next      read words.txt, write the hook idea, then replace the TODOs in index.html and the beats in sound.json
  render    bash reel-kit/tools/render.sh {os.path.relpath(D, REPO)}
""")
