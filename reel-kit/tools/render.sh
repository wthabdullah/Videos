#!/usr/bin/env bash
# Mix, check, render and proof a reel.   bash reel-kit/tools/render.sh videos/<slug> [draft]
# 1. mixes assets/audio/mix.wav from sound.json
# 2. runs the HyperFrames check (errors stop the render)
# 3. renders renders/<slug>.mp4 (delivery quality; "draft" for a quick pass)
# 4. puts the mix back in untouched (the renderer may lower the level for a peak) and reports loudness
# 5. writes renders/<slug>-proof.jpg: a frame every 1.5 s, to read before anyone else sees it
set -euo pipefail
KIT="$(cd "$(dirname "$0")/.." && pwd)"
P="$(cd "$1" && pwd)"; SLUG="$(basename "$P")"; Q="${2:-delivery}"
HF="npx --yes hyperframes@0.10.46"
export TMPDIR="${TMPDIR:-/tmp}"
python3 "$KIT/tools/mix.py" "$P"
cd "$P"
if ! $HF check >"$TMPDIR/check-$SLUG.txt" 2>&1; then
  grep -E "✗" "$TMPDIR/check-$SLUG.txt" | head -20 || true
  echo "check failed (full report: $TMPDIR/check-$SLUG.txt). Fix it, or render anyway with FORCE=1."
  [ "${FORCE:-0}" = "1" ] || exit 1
fi
[ "$Q" = "draft" ] && QF="draft" || QF="delivery"
$HF render -q "$QF" -o "renders/$SLUG.mp4" --quiet 2>&1 | grep -vE "beginFrame|404" || true
ffmpeg -v error -y -i "renders/$SLUG.mp4" -i assets/audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest \
  -movflags +faststart "renders/.tmp.mp4" && mv "renders/.tmp.mp4" "renders/$SLUG.mp4"
ffmpeg -nostats -i "renders/$SLUG.mp4" -af ebur128=peak=true -f null - 2>&1 | grep -E " I:| Peak:" | tail -2
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "renders/$SLUG.mp4")
N=$(python3 -c "import math;print(math.ceil($D/1.5))")
COLS=8; ROWS=$(( (N + COLS - 1) / COLS ))
ffmpeg -v error -y -i "renders/$SLUG.mp4" -vf "fps=1/1.5,scale=216:-1,tile=${COLS}x${ROWS}" -frames:v 1 "renders/$SLUG-proof.jpg"
echo "rendered renders/$SLUG.mp4 (${D}s); proof sheet renders/$SLUG-proof.jpg"
