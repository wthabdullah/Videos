#!/bin/bash
# tools/build.sh          renders the film (4 workers, resumes where it stopped), mixes the sound, writes renders/
# tools/build.sh mux      only puts picture and sound together again
set -e; cd "$(dirname "$0")/.."; PY=${PY:-python3}; mkdir -p out/chunks renders
if [ "$1" != mux ]; then
  for f in out/chunks/*.lock; do [ -e "$f" ] && ! kill -0 "$(cat "$f")" 2>/dev/null && rm "$f"; done
  for w in 1 2 3 4; do node tools/render.mjs run > out/w$w.log 2>&1 & done; wait
  $PY tools/mix.py
fi
N=$(ls out/chunks/c*.mkv | wc -l); [ "$N" = 72 ] || { echo "only $N of 72 chunks"; exit 1; }
for f in "$PWD"/out/chunks/c*.mkv; do echo "file '$f'"; done > out/list.txt
[ -e out/picture.mp4 ] && [ "$1" = mux ] || ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -crf 19 -maxrate 18M -bufsize 30M -profile:v high -level 4.2 -g 120 -colorspace bt709 -color_primaries bt709 -color_trc bt709 out/picture.mp4
mux(){ ffmpeg -v error -y -i out/picture.mp4 -i "$1" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$2"; }
mux assets/audio/mix.wav renders/job-attainment-reel.mp4
mux assets/audio/mix-no-beat.wav renders/job-attainment-reel-no-beat.mp4
ls -la renders
