#!/usr/bin/env bash
# Prepare une machine neuve (rien n'est refait si c'est deja la)
set -e
cd "$(dirname "$0")"
python3 -c 'import numpy,numba,PIL' 2>/dev/null || pip install -q numpy numba pillow
command -v ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg)
[ -f /usr/share/fonts/opentype/inter/Inter-Black.otf ] || (apt-get update -qq && apt-get install -y -qq fonts-inter)
[ -d node_modules/three ] || npm install --silent
echo pret
