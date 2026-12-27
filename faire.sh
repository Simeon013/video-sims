#!/usr/bin/env bash
# Fabrique un episode decrit dans episodes.json, de la simulation a la video : ./faire.sh devine_01
set -euo pipefail
cd "$(dirname "$0")"; n=$1; mkdir -p data images sorties
case $n in devine*) s=sim_devine.py;; course*) s=sim_course.py;; matiere*) s=sim_matiere.py;; gelee) s=sim_gelee.py;; *) echo "nom inconnu : $n"; exit 1;; esac
python3 $s "$n"; python3 son.py "$n"
npx esbuild videos.js --bundle --outfile=dist.js --log-level=error
rm -rf "images/$n"; ./un.sh "$n"
