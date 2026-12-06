# Source: LilSki's Road America for Assetto Corsa

| | |
|---|---|
| File | `lilski_road_america_1.0.7z` (the user's Google Drive link, downloaded 5 Dec 2026) |
| Size | 262,504,236 bytes; 655 MiB unpacked |
| sha256 | `d8746eb18f71b6a6e4b1aad6ac967a869eae59166f75dd0f2971f4bbdce3e115` |
| Track | `lilski_road_america` 1.0, LilSki, 2019-2020 (ui_track.json: version 1.0, year 2019; kn5 dated May-Aug 2020) |
| Layout | one: Road America, 6,515 m (ui_track.json), clockwise, 43 pit boxes, width "9m-12m" |
| Location | ui_track.json: 43°48′54″ N, "87°60′42″" W (= 88°00′42″ W), ~2 km north-west of the circuit. The circuit is at about 43.798 N, 87.989 W (`tracks/road_america/build.json`) |
| Licence | **none in the archive** (no readme or licence file). Treated as private: personal use only until LilSki's permission is recorded |

**Private use only.** These are LilSki's files. They stay out of git (`.gitignore`), and anything built from them
ships only as a private build for the user. Ask LilSki before sharing anything made from them.

## What is in it (tools/roadam/scenery/inventory.py; work/scenery/inventory.txt)

| kn5 | what | triangles |
|---|---|---|
| `lilski_road_america.kn5` | walls, tyre stacks (1.65 M triangles alone), armco, catch fences, SAFER barrier, wall signs | 2,190,309 |
| `land.kn5` | the ground: kerbs (`01CURB*`, also the physics kerbs), grass, run-off, road visuals, sand trap, rocks | 152,926 |
| `objects.kn5` | bleachers, paddock buildings, SF building and flag bridge, Corvette / Continental / Sargento bridges, victory circle (the podium), marshal huts, TV towers, signage, portaloos | 259,123 |
| `trees.kn5` | tree cards (three species, bushes, a tree wall) | 122,604 |
| `veh.kn5` | parked cars, tents, RVs | 188,732 |
| `crew.kn5`, `people.kn5`, `animated_marshal_*.kn5`, `blimp.kn5`, `scout_plane.kn5`, `generators.kn5` | AC crew and spectators, animated extras (CSP `.ksanim`), portable lights | — |
| `groove.kn5`, `sandtrapblends.kn5` | painted lines, rubber, blends | 68,303 |
| `phy.kn5` | physics: `01ROAD` / `02ROAD` (road), `01PITS`, `01WALL` (76), `01GRASS`, `01SAND`, `01OUT`, `01KERB` (6 apex pads) | 278,715 |
| `spawns.kn5` | `AC_START_0..42`, `AC_PIT_0..42`, `AC_TIME_0..2`, `AC_HOTLAP_START_0` | — |
| `moto.kn5`, `models_moto.ini` | a motorcycle variant (not used) | — |

Physics surface keys (`data/surfaces.ini`): ROAD 0.98, EXTEND 0.97, PITS 0.95, SAND 0.80 (invalid), CURB 0.96, PADDOCK
0.95 (invalid), GRASS 0.60 (invalid).
