#!/bin/bash
# Un personaggio dall'inizio alla fine: cottura, alleggerimento, prese, controlli.
# uso: tools/personaggio.sh nome [oggetto:lato ...]      es. tools/personaggio.sh umarell bastone:r
# PY = python con bpy, numpy, scipy, pillow, opencv. LOG e CLOTH_CACHE = cartelle temporanee.
set -e; cd "$(dirname "$0")/.."; n=$1; shift; PY=${PY:-python3}; LOG=${LOG:-$(mktemp -d)}; export CLOTH_CACHE=${CLOTH_CACHE:-$LOG/cache} OMP_NUM_THREADS=1
$PY tools/blender/cast.py "$n" > "$LOG/$n.cottura.txt" 2>&1 || { tail -n 5 "$LOG/$n.cottura.txt"; exit 1; }
$PY tools/blender/teste.py "$n" | tail -n 2
$PY tools/blender/ammorbidisci.py "$n"
node tools/optimize.mjs "$n"
for o in "$@"; do $PY tools/blender/prese.py "$n:$o" | tail -n 3; done
$PY tools/blender/compenetra.py --ott "$n" | tail -n 1
$PY tools/blender/giunti.py "$n" | grep "== $n"
