#!/bin/sh
# A run-off / ground change tested in ~15 min, not a full build (~60): trackgen on a copy of the inputs (a variant yaml),
# its collision ground (TRN0), the barriers stage (Fenryr's walls, hybrid, refill) on the last terrain's drape, then the
# lint's ground and track-space checks with that TRN in the last package.  Passing here is not shipping: the change
# still goes through build_all.sh and every gate.  Leaves work/inputs_v1 alone (a build may be reading it).
#   sh tools/roadam/scenery/ground_quick.sh <out dir> <variant yaml> [<package dir>]
set -e
export ARAGON_TEST_MAX_CELLS=1100     # report the count instead of failing (never in a build)
R="$PWD"; mkdir -p "$1/in"; OUT="$(cd "$1" && pwd)"; Y="$2"; PKG="${3:-$R/work/a1/h/prune/package}"
. tools/roadam/env.sh
K="$PY $R/tools/roadam/kmt_run.py"
cp work/inputs_v1/* "$OUT/in/" 2>/dev/null || true
cp "$Y" "$OUT/in/roadamerica.yaml"
$PY tools/roadam/scenery/runoff_fenryr.py third_party_private/ra_ac "$OUT/in/centerline.csv" "$OUT/in/runoff_fenryr.geojson" \
    > "$OUT/runoff.log"
( cd vendor/kuwait-f1-mod/tools/package && $K trackgen.cli build --centerline "$OUT/in/centerline.csv" \
    --config "$OUT/in/roadamerica.yaml" --out "$OUT/tg" > "$OUT/trackgen.log" 2>&1 )
GD="$OUT/tg/gamedata"
$PY - <<PY > "$OUT/collision_tg.log"
from pathlib import Path
import sys; sys.path.insert(0, "$R/tools/roadam"); import kmt_run; kmt_run.install()
from kuwaitpkg import aispline, collision
collision.MAX_CELLS = 1100
gd, out = Path("$GD"), Path("$OUT/track")
out.mkdir(parents=True, exist_ok=True)
aispline.write_aispline(gd, out, "roadame")
collision.run(Path("$OUT/tg/Road America_collision.obj"), Path("$OUT/collision_tg"), gamedata=gd,
              aispline_xml=out / "roadame_ai_track.aispline.xml", code="roadame")
PY
sh tools/roadam/scenery/build_walls.sh "$OUT/collision" "$OUT/tg/Road America_collision.obj" \
    "$OUT/tg/Road America_visual.obj" "$GD" "$OUT/collision_tg/roadame_terrain.trn" \
    "$OUT/track/roadame_ai_track.aispline.xml" "$R/work/a1/terrain/align/drape.npz" || true
grep -E '"cells"|FAILED' "$OUT/collision/walls/collision.log" | tail -2
[ -f "$OUT/collision/roadame_terrain.trn" ] || exit 1
( cd vendor/kuwait-f1-mod/tools/package && $PY "$R/tools/roadam/scenery/lint_trn.py" "$PKG" "$GD" \
    "$OUT/collision/roadame_terrain.trn" )
