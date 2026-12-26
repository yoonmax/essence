#!/bin/bash
# Finish the original negative at 24 fps and create the site encode.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p ../deliverables ../web/public
node_modules/.bin/remotion render Essence ../deliverables/ESSENCE-master.mp4 \
  --concurrency=3 --timeout=180000 --crf=12 --jpeg-quality=99 --audio-bitrate=320k \
  --color-space=bt709 --x264-preset=medium
node_modules/.bin/remotion still Poster ../web/public/thumbnail.jpg \
  --timeout=180000 --image-format=jpeg --jpeg-quality=95
ffmpeg -v error -y -i ../deliverables/ESSENCE-master.mp4 \
  -c:v libx264 -pix_fmt yuv420p -threads 5 -preset slow -crf 17 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a copy \
  -movflags +faststart ../web/public/essence.mp4
