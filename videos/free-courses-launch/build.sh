#!/usr/bin/env bash
# Rebuild the full video: original cut (first 46.333 s, audio untouched) + new tail.
# Usage: bash build.sh /path/to/03_Free_Courses_Launch_-_VSO__PMYP_and_Bargad.mp4
set -euo pipefail
ORIG="${1:?path to the original 03 Free Courses Launch mp4}"
cd "$(dirname "$0")"
python3 make_audio.py
npx --yes hyperframes@0.10.33 render -q standard --video-frame-format png -o renders/tail.mp4
ffmpeg -v error -y -i "$ORIG" -i renders/tail.mp4 -i assets/sfx/tail_mix.wav -filter_complex \
"[0:v]trim=end_frame=1390,setpts=PTS-STARTPTS,format=yuv420p,setsar=1[v0];\
[1:v]fps=30,setpts=PTS-STARTPTS,format=yuv420p,setsar=1[v1];[v0][v1]concat=n=2:v=1:a=0[v];\
[0:a]atrim=0:46.3333,asetpts=PTS-STARTPTS,afade=t=out:st=46.30:d=0.03[a0];\
[2:a]volume=-2.5dB,asetpts=PTS-STARTPTS[a1];[a0][a1]concat=n=2:v=0:a=1[a]" \
-map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 30 \
-c:a aac -b:a 192k -movflags +faststart renders/free-courses-launch-v2.mp4
echo "wrote renders/free-courses-launch-v2.mp4"
