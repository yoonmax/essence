#!/bin/bash
# Finish in UHD and downsample the graded master for the website.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p ../deliverables ../web/public
master=../deliverables/ESSENCE-4K.mp4
node_modules/.bin/remotion render Essence "$master" --scale=2 \
  --concurrency=3 --timeout=180000 --crf=15 --jpeg-quality=99 --audio-bitrate=320k \
  --color-space=bt709 --x264-preset=fast
node_modules/.bin/remotion still Poster ../web/public/thumbnail.jpg \
  --timeout=180000 --image-format=jpeg --jpeg-quality=95
ffmpeg -v error -y -i "$master" -vf scale=1920:1080:flags=lanczos \
  -c:v libx264 -pix_fmt yuv420p -threads 6 -preset medium -crf 16 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a copy \
  -movflags +faststart ../web/public/essence.mp4
