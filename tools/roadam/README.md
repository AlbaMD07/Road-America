# tools/roadam: Road America's build tools

A copy of MotorLand Aragón's `tools/aragon/` at 0.55 (Aragón commit `3d2a3b6`), renamed mechanically
(`aragonm` → `roadame`, `paul_ricard` → `texas_nat`, `fn_aragon` → `ra_ac`, `tools/aragon` → `tools/roadam`), plus
Road America's own tools. **A renamed tool is not an adapted one** (docs/LESSONS_RA.md 7): each is read, its Aragón
values replaced by Road America's measured ones, and moved to the "adapted" list before a build relies on it.

## Adapted or new (5 Dec 2026)

| tool | what | state |
|---|---|---|
| `geometry.sh` | Phases 1-2 in one run: inputs, kerbs, pit wall, trackgen, ground collision | new; runs clean (969 cells, 0 holes) |
| `prepare_inputs.py` | LilSki's layout at the track root, `phy.kn5`, `spawns.kn5`; edges parsed either way, z sign measured, unequal sides paired; kerbs from `land.kn5` | adapted |
| `kerbs_ac.py` | LilSki's kerb runs → trackgen traced kerbs (1.5 m) | new |
| `pit_wall_follow_ac.py` | LilSki's pit wall (`VISWALL.074`, `armco.PIT`) → trackgen `wall_follow_csv` | new (Aragón's is `visual/pit_wall_follow_ac.py`) |
| `plan_view.py` | plan-view drawing of the inputs (no renders needed) | new |
| `ac_markers.py`, `env.sh` | paths only | adapted |
| `kmt_run.py` | trackgen hooks (EA crossfall, collision rows, pit-wall window) used as they are | **partly**: the hooks below are still Aragón's |

## Still Aragón's values (to adapt before the assembly)

| tool | Aragón-specific | Road America |
|---|---|---|
| `kmt_run.py` route9 | `ARAGON_MERGE`, `ARAGON_DROP`, 16 corner lines | trackgen's 16: drop T1 and T16 (front-straight kinks), merge nothing? (to measure: corner spacing) |
| `kmt_run.py` route7/10/11 | 18 official corners | 14 (`corners_official.csv`) |
| `kmt_run.py` camtrack | Aragón's 9 camera complexes | Road America's (T1, T3, T5, T6, T7-T8, Carousel, Kink, Canada, T13-T14) |
| `kmt_run.py` f1garages, sceneaudit; `specfix.py` | Aragón's pit set is mirrored (anticlockwise, pits on the left) | Road America is as Bahrain: the mirror hooks come out (measure the building side first) |
| `kmt_run.py` route3/stocklayers, `aragon_flags.py` | Spain's flag | the US flag |
| `kmt_run.py` colourfix; `build.json` colours | Fenryr's kerb colours | LilSki's `curbs.dds` sampled, never desaturated |
| `kmt_run.py` soundzones; `trees_xz.py` | Fenryr's tree cards | LilSki's `trees.kn5` |
| `scenery/*`, `visual/*` | Fenryr's material names (his ground, pit wall, boards, soil), `aragon.kn5`/`others.kn5`/`gp.kn5`/`physics.kn5` | LilSki's (`docs/reviews/RA_SOURCE.md`, inventory) |
| `garage_boxes.py` values in `build_all.sh` | `GAR_FIRST=405`, `GAR_LAT=7.7` | pit s 848, lateral from his boxes (9.45 m to his line) |
| `racescenes` podium in `build_all.sh` | Fenryr's podium | LilSki's `victory_circle` (objects.kn5) |
| `brakeboards` corners in `build_all.sh` | Aragón's T1, T5, T9, T13 | T1, T5, T8, T12 (Canada) and T14: the heavy stops (lapsim) |
| `crowd_colours.py` row | `catalunya` | a US row (`texas` / `miami`) |
| `career/*`, `make_swofty.py`, `manifest_aragon.py`, `pace/*` | Aragón's names, values, laps, ERS | Road America's (`tracks/road_america/build.json`) |
| `dubai/*` | copies of Dubai's tools as of Aragón 0.55 | re-copy from Dubai's latest before use (community lesson 16) |
