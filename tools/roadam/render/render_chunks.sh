#!/bin/sh
# Render a views.json in chunks of N views per Blender run (each view crops the scene to its radius; a chunk of 20 at
# 960x540 takes ~6 min and stays well under 15 GB), skipping views already rendered (WG's render_each.sh, batched).
#   sh tools/roadam/render/render_chunks.sh <scene> <views.json> <out dir> [chunk] [samples]
set -e
R="$(cd "$(dirname "$0")/../../.." && pwd)"
SCENE="$1"; VIEWS="$2"; OUT="$3"; N="${4:-20}"; SAMPLES="${5:-12}"
mkdir -p "$OUT/_chunks"
python3 - "$VIEWS" "$OUT" "$N" <<'P'
import json, sys, os
vs, out, n = json.load(open(sys.argv[1])), sys.argv[2], int(sys.argv[3])
todo = [v for v in vs if not os.path.exists(f"{out}/{v['name']}.png")]
for k in range(0, len(todo), n):
    json.dump(todo[k:k + n], open(f"{out}/_chunks/c{k // n:03d}.json", "w"))
print(len(todo), "to render")
P
for c in "$OUT"/_chunks/c*.json; do
    blender -b --python "$R/tools/roadam/render/brender.py" -- "$SCENE" "$c" "$OUT" "$SAMPLES" > "$c.log" 2>&1 \
        || { tail -3 "$c.log"; exit 1; }
    grep RENDERED "$c.log"; rm -f "$c"
done
