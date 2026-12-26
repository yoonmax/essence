#!/bin/bash
# Finish in UHD and downsample the graded master for the website.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p ../deliverables ../web/public ../work
master=../deliverables/ESSENCE-4K.mp4
node_modules/.bin/remotion render Essence ../work/composite.mp4 --scale=2 \
  --concurrency=3 --timeout=180000 --crf=15 --jpeg-quality=99 --audio-bitrate=320k \
  --color-space=bt709 --x264-preset=fast
node_modules/.bin/remotion still Poster ../web/public/thumbnail.jpg \
  --timeout=180000 --image-format=jpeg --jpeg-quality=95
# Match the Remotion timeline at sample zero. Encode from the lossless
# stereo master so the MP4 edit list excludes the AAC encoder padding.
ffmpeg -v error -y -i ../work/composite.mp4 -i public/mix.wav -map 0:v -map 1:a \
  -c:v copy -c:a aac -b:a 320k -movflags +faststart -t 38 "$master"
python3 verify.py "$master"
ffmpeg -v error -y -i "$master" -vf scale=1920:1080:flags=lanczos \
  -c:v libx264 -pix_fmt yuv420p -threads 6 -preset medium -crf 16 -maxrate 17M -bufsize 30M -fps_mode cfr -r 60 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a copy \
  -movflags +faststart ../web/public/essence.mp4
python3 verify.py ../web/public/essence.mp4
