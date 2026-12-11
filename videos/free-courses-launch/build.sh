#!/usr/bin/env bash
# Rebuild Free Courses Launch v3 from the original export.
# Usage: bash build.sh /path/to/03_Free_Courses_Launch_-_VSO__PMYP_and_Bargad.mp4
#
# Audio: the original voiceover and SFX, unchanged except one edit requested by
# the team: "So follow up to" (43.40-44.50 s in the original) is cut, so the
# closing line reads "Start your learning journey with VSO." Everything after
# moves 1.10 s earlier. The Digital Youth Hub section's own SFX/music start at 45.233 s.
set -euo pipefail
ORIG="${1:?path to the original 03 Free Courses Launch mp4}"
cd "$(dirname "$0")"
python3 tools/remove_strip.py "$ORIG" assets/video/original-nostrip.mp4 18.6
python3 make_audio.py
npx --yes hyperframes@0.10.33 render -q standard --video-frame-format png -o renders/visual.mp4
ffmpeg -v error -y -i renders/visual.mp4 -i "$ORIG" -i assets/sfx/tail_mix.wav -filter_complex \
"[1:a]atrim=0:43.40,asetpts=PTS-STARTPTS[a0];\
[1:a]atrim=44.50:46.3333,asetpts=PTS-STARTPTS,afade=t=out:st=1.80:d=0.03[a1];\
[a0][a1]acrossfade=d=0.015:c1=tri:c2=tri[vo];\
[2:a]volume=-2.5dB,adelay=45233|45233[tail];\
[vo][tail]amix=inputs=2:normalize=0:duration=longest[a]" \
-map 0:v -map "[a]" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 30 \
-c:a aac -b:a 192k -t 57.2333 -movflags +faststart renders/free-courses-launch-v3.mp4
echo "wrote renders/free-courses-launch-v3.mp4"
