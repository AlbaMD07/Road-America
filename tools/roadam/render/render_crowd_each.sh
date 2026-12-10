#!/bin/sh
# One Blender run per view (views far apart would load the whole scene at once): brender_crowd.py.
#   sh render_crowd_each.sh <scene> <views.json> <out dir> <crowd_audit.json> [samples]
set -e
R="$(cd "$(dirname "$0")/../../.." && pwd)"
SCENE="$1"; VIEWS="$2"; OUT="$3"; AUD="$4"; S="${5:-12}"
mkdir -p "$OUT/_one"
n=$(python3 -c "import json,sys; print(len(json.load(open(sys.argv[1]))))" "$VIEWS")
i=0
while [ $i -lt $n ]; do
    name=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))[int(sys.argv[2])]['name'])" "$VIEWS" $i)
    if [ ! -f "$OUT/$name.png" ]; then
        python3 -c "import json,sys; json.dump([json.load(open(sys.argv[1]))[int(sys.argv[2])]], open(sys.argv[3],'w'))" "$VIEWS" $i "$OUT/_one/v.json"
        blender -b --python "$R/tools/roadam/render/brender_crowd.py" -- "$SCENE" "$OUT/_one/v.json" "$OUT" "$S" "$AUD" > "$OUT/_one/log" 2>&1 || { tail -3 "$OUT/_one/log"; exit 1; }
        echo "$name"
    fi
    i=$((i + 1))
done
