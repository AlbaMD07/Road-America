#!/bin/sh
# Road America, Phase 1-2 (no EA package needed): LilSki's AC layout -> trackgen inputs -> trackgen (through Aragón's
# hooks: EA crossfall, collision rows, the pit wall's window) -> the ground collision the scenery stands on.
#   sh tools/roadam/geometry.sh            (from the repo root; writes work/, private)
set -e
R="$PWD"
. tools/roadam/env.sh
export PYTHONPATH="$PYTHONPATH:$R/vendor/kuwait-f1-mod/tools/trackgen"
IN="$R/work/inputs_v1"
$PY -I tools/roadam/prepare_inputs.py third_party_private/ra_ac "$IN" > work/prepare.log
$PY -I tools/roadam/kerbs_ac.py "$IN" > work/kerbs_ac.log                   # LilSki's 31 kerb runs
$PY -I tools/roadam/pit_wall_follow_ac.py third_party_private/ra_ac "$IN/pit_lane.csv" "$IN/pit_wall_follow.csv" > work/pitwall.log
cp tracks/road_america/trackgen/roadamerica.yaml "$IN/"
rm -rf "${R:?}/work/ra_v1"
( cd vendor/kuwait-f1-mod/tools/package && $PY "$R/tools/roadam/kmt_run.py" trackgen.cli build --centerline "$IN/centerline.csv" \
    --config "$IN/roadamerica.yaml" --out "$R/work/ra_v1" > "$R/work/trackgen.log" 2>&1 )
mkdir -p work/a1
$PY - <<PY > work/a1/collision.log 2>&1
from pathlib import Path
import sys; sys.path.insert(0, "$R/tools/roadam"); import kmt_run; kmt_run.install()
from kuwaitpkg import aispline, collision
collision.MAX_CELLS = 1100      # the ground the scenery and walls stand on (not shipped); the shipped TRN keeps 1,000
gd, out = Path("$R/work/ra_v1/gamedata"), Path("$R/work/a1/track")
out.mkdir(parents=True, exist_ok=True)
aispline.write_aispline(gd, out, "roadame")
collision.run(Path("$R/work/ra_v1/Road America_collision.obj"), Path("$R/work/a1/collision_tg"), gamedata=gd,
              aispline_xml=out / "roadame_ai_track.aispline.xml", code="roadame")
PY
grep -E '"(cells|track_holes|height_steps_over_25cm|pit_lane_holes)"' work/a1/collision_tg/build_report.json work/a1/collision_tg/check.json
