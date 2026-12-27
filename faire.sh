#!/usr/bin/env bash
# Usage : ./faire.sh gelee|animal|course
set -euo pipefail
cd "$(dirname "$0")"; n=$1; mkdir -p data images
python3 "sim_$n.py"; python3 son.py "$n"
npx esbuild videos.js --bundle --outfile=dist.js --log-level=error
rm -rf "images/$n"; node rendre.mjs "$n" "images/$n"
ffmpeg -y -loglevel error -framerate 30 -i "images/$n/%05d.jpg" -i "data/$n.wav" -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$n.mp4"
