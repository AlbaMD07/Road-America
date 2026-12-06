# source tools/roadam/env.sh   (from the repo root): the Kuwait toolchain on the path, Aragón's track.json
export PYTHONPATH="$PWD/vendor/kuwait-f1-mod/tools/egoformats:$PWD/vendor/kuwait-f1-mod/tools/package:$PWD/vendor/kuwait-f1-mod/tools/acformats:$PWD/vendor/kuwait-f1-mod/tools/terraingen:$PWD/vendor/kuwait-f1-mod/tools/audit/community:$PWD/tools/roadam"
export TRACK_JSON="$PWD/tracks/road_america/build.json"   # build code roadame; ship code road_america
PY="$PWD/vendor/kuwait-f1-mod/.venv/bin/python"
# KMT's zstd frame cache (vendor/kuwait-f1-mod/docs/FAST_BUILDS.md): level-19 frames kept under the hash of what they
# hold, so unchanged AI tables, textures and buffers are not compressed again by every step; byte-identical output
export ERP_ZSTD_CACHE="$PWD/work/zstd_cache"
