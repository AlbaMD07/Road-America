#!/bin/sh
# A collision-road change tested in ~5 min, not a full build (~60): trackgen (its collision road only), spliced into
# the barriers stage's hybrid OBJ (walls, refill strips and all else as built), KMT's collision builder, then the
# lint's ground checks with that TRN in the last package, and the wheel-track jolt.  Passing here is not shipping:
# the change still goes through build_all.sh and every gate.
#   sh tools/roadam/scenery/road_quick.sh <out dir> [<package dir, default work/a1/h_0.27/prune/package>]
set -e
export ARAGON_TEST_MAX_CELLS=1100
R="$PWD"; mkdir -p "$1"; OUT="$(cd "$1" && pwd)"; PKG="${2:-$R/work/a1/h_0.27/prune/package}"
. tools/roadam/env.sh
K="$PY $R/tools/roadam/kmt_run.py"
cp "${ARAGON_YAML:-tracks/road_america/trackgen/roadamerica.yaml}" work/inputs_v1/roadamerica.yaml     # ARAGON_YAML: a variant to test
( cd vendor/kuwait-f1-mod/tools/package && $K trackgen.cli build --centerline "$R/work/inputs_v1/centerline.csv" \
    --config "$R/work/inputs_v1/roadamerica.yaml" --out "$OUT/tg" > "$OUT/trackgen.log" 2>&1 )
$PY tools/roadam/scenery/splice_road.py "$R/work/a1/collision/walls/hybrid_collision.obj" \
    "$OUT/tg/Road America_collision.obj" "$OUT/hybrid.obj"
( cd vendor/kuwait-f1-mod/tools/package && $PY "$R/tools/roadam/scenery/build_collision.py" "$OUT/hybrid.obj" "$OUT" \
    "$R/work/ra_v1/gamedata" "$R/work/a1/track/roadame_ai_track.aispline.xml" > "$OUT/collision.log" 2>&1 ) || true
grep -E '"cells"|FAILED' "$OUT/collision.log"
[ -f "$OUT/roadame_terrain.trn" ] || exit 1
( cd vendor/kuwait-f1-mod/tools/package && $PY "$R/tools/roadam/scenery/lint_trn.py" "$PKG" "$R/work/ra_v1/gamedata" \
    "$OUT/roadame_terrain.trn" )
TRACK_JSON="$R/tracks/road_america/track.json" $PY tools/roadam/qa/wheel_jolts.py "$R/work/a1/h_0.26/ship/road_america.erp@$OUT/roadame_terrain.trn" \
    --at 4300-4650 | head -3
