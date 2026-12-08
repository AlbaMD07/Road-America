#!/bin/sh
# Ship a finished build (lesson 32: no step may be skipped): ship code, Road America's own values, the Swofty addon with
# its db.sets, the ship gates.  sh tools/roadam/ship.sh <build pkg dir> <build name, e.g. r8> <version, e.g. 1.7.0>
set -e
R="$(cd "$(dirname "$0")/../.." && pwd)"; cd "$R" && . tools/roadam/env.sh
P="$1"; N="$2"; V="$3"; S="work/ship_$N"; D="builds_private/$N"
$PY tools/roadam/shipcode.py "$P" "$S" road_america "$V"
$PY tools/roadam/career/own_values_ra.py third_party_private/db/gamedatabases.2025.bin "$S/manifest.json" "$S/manifest.json" "$S/own_ops.json"
$PY tools/roadam/deliver.py "$S" "$D" "$N" "$V" --db-sets
sh tools/roadam/ship_gates.sh "$S" "$D" "$V"
