#!/bin/sh
# Aragón, the donor-independent stages: geometry -> trackgen -> track logic -> collision.
# Run from the repo root.  Reads third_party_private/ra_ac (Fenryr, personal use); writes work/ (private).
set -e
. tools/roadam/env.sh
$PY tools/roadam/prepare_inputs.py third_party_private/ra_ac work/inputs_v1
cp tracks/road_america/trackgen/roadamerica.yaml work/inputs_v1/
rm -rf work/ra_v1
$PY -m trackgen.cli build --centerline work/inputs_v1/centerline.csv --config work/inputs_v1/roadamerica.yaml --out work/ra_v1
$PY - <<'PY'
from pathlib import Path
from kuwaitpkg import aispline, collision, stockfiles
gd, out = Path("work/ra_v1/gamedata"), Path("work/a1/track")
out.mkdir(parents=True, exist_ok=True)
docs, rep = stockfiles.build(gd)                        # AI spline, track space, quadtree, markup
aispline.write_aispline(gd, out, "road_america")
aispline.write_trackspacespline(gd, out, "road_america")
collision.run(Path("work/ra_v1/Road America_collision.obj"), Path("work/a1/collision"), gamedata=gd,
              aispline_xml=out / "road_america_ai_track.aispline.xml", code="road_america")
PY
