#!/bin/bash
# tools/shots.sh OUTDIR t1 t2 ...   stills in four parallel workers, then one contact sheet (OUTDIR/sheet.png)
cd "$(dirname "$0")/.."; O=$1; shift; mkdir -p "$O"; rm -f "$O"/s*.png; n=$#; a=("$@")
for w in 0 1 2 3; do l=(); for ((i=w;i<n;i+=4)); do l+=("${a[$i]}"); done; [ ${#l[@]} -gt 0 ] && OUT="$O" node tools/render.mjs still "${l[@]}" 2>&1 | grep -v "GL Driver" & done; wait
C=${COLS:-5}; montage -version >/dev/null 2>&1 && HAVE=1
ffmpeg -v error -y -pattern_type glob -i "$O/s*.png" -vf "scale=${TW:-420}:-1,tile=${C}x$(( (n+C-1)/C )):padding=6:color=white" -frames:v 1 "$O/sheet.png"
