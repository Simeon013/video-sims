#!/usr/bin/env bash
# La journee complete : choisir, fabriquer, controler, publier.
#   ./jour.sh            fabrique et controle seulement
#   ./jour.sh --publier  programme aussi l'envoi
set -uo pipefail
cd "$(dirname "$0")"; mkdir -p sorties data images
L=$(python3 planifier.py) || exit 1; echo "Episodes : $L"
npx esbuild videos.js --bundle --outfile=dist.js --log-level=error || exit 1
simuler(){ case $1 in devine*) s=sim_devine.py;; course*) s=sim_course.py;; arene*) a=$(python3 -c "import json;print(json.load(open('episodes.json'))['$1']['arene'])"); [ $a = chateaux ] && { node sim_chateaux.mjs $1 && python3 son.py $1; return; }; s=sim_$a.py;; esac; python3 $s $1 && python3 son.py $1; }
for n in $L; do simuler $n || echo "ECHEC simulation $n"; done
echo $L | tr ' ' '\n' | xargs -P 3 -I{} sh -c './un.sh {} >sorties/{}.log 2>&1 || echo "ECHEC rendu {}"'
i=0; ko=0
for n in $L; do i=$((i+1))
  if ! python3 controler.py sorties/$n.mp4; then ko=1; continue; fi
  if [ "${1:-}" = --publier ]; then
    h=$(date -u -d "today $((15+i)):05" +%FT%TZ); [ "$(date -u +%s)" -lt "$(date -d "$h" +%s)" ] || h=$(date -u -d "+$((i*20)) minutes" +%FT%TZ)
    python3 publier.py $n --heure "$h" && python3 planifier.py --publie $n || ko=1
  fi
done
exit $ko
