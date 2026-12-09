#!/bin/sh
# Run one of Dubai's audit tools (tools/dubai/*.py, by module name) or a KMT module on Aragón's shipped package,
# without editing either project (constitution Art. 12): Aragón's env, TRACK_JSON = the ship code (road_america),
# Dubai's tools and KMT's audit tools on the path, KMT's modules through Aragón's import hook (kmt_run.py).
#   sh tools/roadam/audit/run.sh <module> [args...]      (paths absolute; DUBAI=<Dubai-Autodrome checkout>)
R="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$R" && . tools/roadam/env.sh
export TRACK_JSON="${TRACK_JSON_AUDIT:-$R/tracks/road_america/track.json}"
D="${DUBAI:-$R/../Dubai-Autodrome}"   # the checkout's real name: lower case is no folder on a case-sensitive disk (fleet scorecard, 9 Dec)
K="$R/vendor/kuwait-f1-mod/tools"
export PYTHONPATH="$PYTHONPATH:$R/tools/roadam/audit:$R/tools/roadam/dubai:$D/tools/dubai:$K/camtrack:$K/audit/community/audit:$K/telemetry:$R/tools/roadam"
cd "$K/package" && exec "$PY" "$R/tools/roadam/kmt_run.py" "$@"
