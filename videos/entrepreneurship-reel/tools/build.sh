#!/bin/bash
# Letters and grade over the 3D frames in out/f, four pieces at once, then both sound versions.
cd "$(dirname "$0")/.."; set -e; PY=${PY:-python}; mkdir -p out/parts renders; N=1083; Q=271
for i in 0 1 2 3; do a=$((i*Q)); b=$(((i+1)*Q)); [ $b -gt $N ] && b=$N; $PY tools/comp.py out/f film out/parts/$i.mp4 $a $b & p[$i]=$!; done; for x in ${p[@]}; do wait $x; done
for i in 0 1 2 3; do echo "file '$i.mp4'"; done > out/parts/list.txt; ffmpeg -v error -y -f concat -safe 0 -i out/parts/list.txt -c copy out/silent.mp4
[ -f out/mix.wav ] || $PY tools/mix.py
for v in "mix entrepreneurship-reel" "mix-no-music entrepreneurship-reel-no-music"; do set -- $v; ffmpeg -v error -y -i out/silent.mp4 -i out/$1.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart renders/$2.mp4; done
ls -la renders
