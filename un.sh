#!/usr/bin/env bash
# Rend et assemble un episode deja simule : ./un.sh <nom>   (reprend la ou il s'est arrete)
set -euo pipefail
cd "$(dirname "$0")"; n=$1; mkdir -p sorties
# Les images plus vieilles que la simulation viennent d'un autre episode : on les jette
[ -d "images/$n" ] && find "images/$n" -name "*.jpg" ! -newer "data/$n.wav" -delete
node rendre.mjs "$n" "images/$n"
ffmpeg -y -loglevel error -framerate 30 -i "images/$n/%05d.jpg" -i "data/$n.wav" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -ar 44100 -b:a 192k -shortest -movflags +faststart "sorties/$n.mp4"
