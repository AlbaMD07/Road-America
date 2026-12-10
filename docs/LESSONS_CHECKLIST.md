# Every sibling lesson as a Road America check

Made for R10 (10 Dec 2026) from Delhi's `LESSONS_CHECKLIST.md`, with the newer lessons it predates: Aragón 1–48 and
`PITLANE_CHECKLIST.md`, Dubai 1–134, KMT `LESSONS_LEARNED.md` / `LESSONS_COMMUNITY_TRACKS.md` (to H103), Brno 41 and
Watkins Glen 37–45 (WG 1.0.7). Each mistake they record that can happen on Road America is listed with the check that
catches it and Road America's status. Work down it before every build (Delhi lesson 6; trackgates G29).

Status: **done** (checked; the build or lesson that did it), **needs** (waits on EA's files, the user's database or
an in-game look), **open** (a fix or check still to do), **decided** (the user's call), **rule** (a standing rule the
build follows).

## Identity, codes, database

| Mistake (source) | Check on Road America | Status |
|---|---|---|
| A new code crashed career weekends (KMT 1) | a free stock code checked on the user's database | decided: `road_america` (the user, 6 Dec); risk accepted; the code is the first suspect if a weekend crashes |
| The copy slot's values said wrong things: weather, crowd colours, date, grid side, trivia (KMT H98; Dubai 104, 125, 132) | every inherited field set or kept with a reason (`values_ra`) | done: R7 (RA 32), Wisconsin summer, `texas` crowd colours |
| Swofty refused number values (Dubai 114) | every op and override value a string | done: `dbcheck_ship` (R9: 100 track overrides, 519 overrides, 0 problems) |
| Swofty didn't apply `track_overrides` (Dubai 75, 104; Aragón 28) | every value also a `db.set`; `opcheck` | done: R9 292 / 292 resolved |
| A ship check that measured nothing passed (KMT H102; WG 45) | `dbcheck` prints the code and its count; `opcheck` fails on 0 db.sets | done: R10 (RA 41) |
| Swofty addon shape (Dubai 70; Aragón 26) | x.y.z version, `track.<name>` id, minimal `swofty.json`, README inside | done: ship gates, swofty.json shape PASS |
| One install per code (community §2) | the NOTES say: remove the previous build first | rule |
| Race distance over the user's cap (RA 12) | at most 305 km | done: 46 laps, 299.7 km |

## Package contents

| Mistake (source) | Check on Road America | Status |
|---|---|---|
| Another track's identity shipped unseen (Dubai 61) | `pkg_audit.py` | done: every build's pkg_audit gate |
| Placeholder menu art (Dubai 70; Aragón 41) | look at every UI texture | done: R1 (RA 13), US flags the right way round |
| Duplicate crowd ids (Dubai 41) | unique ids, our zones ≥ 5,000,000 | done: `qa/crowd_ids.py` (R10: 302 zones, 0 duplicates, largest 120; largest layer 9,599 items) |
| A stand's back seen from the lap (KMT H23, H55); lint sees only EA's grandstand models (KMT H102) | `qa/stand_back.py` on LilSki's stands by their crowd | needs the user's call: R10 8 of 32 WARN (7 across the infield at 102-151 m; s 2,640 by the Carousel); trackgates G6 not measured by lint (RA 43) |
| Markup type by type against EA (Dubai 132, 134) | `markup_audit` against Bahrain | done: R8 (RA 34) |
| Collision over the game's cell limit (KMT H41) | ≤ 1,000 cells | done: lint (R10 987 cells) |
| Camtrack tiles over 64 (KMT) | ≤ 64 tiles | done: RA 17 |
| Camtrack tile 0 not at grid cell (0, 0): crashed WG W2 on loading (WG 27) | `trackinfo_gate` (trackgates G3) | done: R10 (RA 42), 64 tiles, tile 0 at (0, 0); R1–R9 had (0, 4) |
| Ground seams seen from the road: his ground over ours, apron over or on his, pin-holes to the backstop (RA 44–48; WG 29) | `qa/seams.py` (seen seams, coplanar m², apron over his) before and after | R11: fixes in the terrain stage (`his_meet`, apron_meet cover case, LTROAD cut, backstop 0.25 m); numbers in builds/r11 |
| His access roads (LTROAD) coplanar with our pit lane (RA 45) | seams.py coplanar pairs with ac_land_ltroad | R11: cut under our footprint |
| Imported adverts: the venue's sponsors, another game's studio, dated events (RA 49) | decode every advert atlas; `visual/ads_ea.py` (fails if anything but the two atlases changes) | R11: 66 panels on 14 textures F1's own (EA's adverts, F1 logo, podium strip, F1 / Pirelli flags); Road America's own name kept |

## AI

| Mistake (source) | Check on Road America | Status |
|---|---|---|
| Records laid out from gate 0 (community 1; Aragón 48) | `origin_test` ±10 m, every package including `fom_car` | done: −5 m every build; fom_gate PASS (RA 23) |
| A calibration lost in a rebuild (Dubai 47) | `pace_gate.py` against the recorded reference | done: every build (RA 24) |
| Spikes (Dubai 66) | no one-sample step over 40 km/h | done: R10 13.2 km/h |
| Slider or `lb_min_time` taken for pace levers (Dubai 116–122) | pace only through the records | rule (WG 44: the AI pace is left alone unless the user asks) |
| A new line left the pit route on the old one (community §2) | pit gates against the line | done: lint pit checks |

## Pit lane (Aragón's `PITLANE_CHECKLIST.md`; Dubai 115–130; Brno 41; WG 37, 43)

| Mistake (source) | Check on Road America | Status |
|---|---|---|
| The car in the pit and main lists at once (Aragón 42) | lint `trackspace.reach` | done: RA 22 |
| Walls across garage mouths and paths (Dubai 118, 128) | `pit_system` | done: RA 33 |
| Pit engineers on no stand (Brno 41) | one per stand per mode | done: R9 (RA 35) |
| A stepped pit-lane surface (WG 37) | `pit_smooth_gate.py`: max one-step bump | done: R9 0.045 m (33,060 points), PASS |
| The ground beside the pit lane falling away from it (WG 37, 43) | cross-sections of the built collision beside the lane | needs the user's call: R10 measured his own landform 0.70-0.80 m under the lane at pit s 360-500 (`fix_off` is overridden by `ground_ac`, RA 37) |
| The apron not meeting the pit and paddock edges (WG 43) | `apron_meet` moved edges | done: R10, 71,901 apron triangles re-cut (RA 36) |

## Collision, ground, scenery

| Mistake (source) | Check on Road America | Status |
|---|---|---|
| A tool matching the author's names found nothing (WG 39; RA 19) | the tool's own count, never "skipped" | done: R10 `apron_meet` re-cut 71,901 triangles (R1-R9: "no join"); `bleacher_ground` stops the build on 0 (RA 36, 40) |
| A grass that isn't EA's (WG 38) | EA's `core_grass_a_04` at EA's tint | done: R10 (RA 38) |
| Rails stepping on hills (WG 40) | pieces pitched to the ground at both ends | done: R10 (RA 39) |
| Gaps in walls behind marshal gates; bare cut ends (WG 41, 42) | set-back walls overlap the gap; EA end pieces | done: R10 (RA 39) |
| Crowd floating, sunk, on roofs, facing away (Dubai 131; Aragón 34; RA R10) | `crowd_audit.py` per member, then renders | done: R10 (RA 40): 9 bleachers 829 / 829 on a seat (R9 485); podium crowd on the ground (R9 4.6 m under); floating 959 -> 337 |
| A lint check passed on nothing (KMT H102) | count what each check measured | rule |
| A probe number believed without a look (Dubai 37, 54) | lap and pit survey renders before and after | done: R10 (321 lap views + pit views) |
| Start lights at the donor's place (Dubai 113) | ahead of pole, hung over the line | done: RA 11 |
| Country flags wrong or dull (Dubai 49) | US flag, 13 stripes, canton top left | done: RA 13 |

## Process

| Mistake (source) | Rule on Road America |
|---|---|
| Disk filled mid-build (Dubai 39; Aragón 11) | `df` first; delete stage copies |
| An edited running script (Dubai 94) | never edit a build script while it runs |
| A change that changed nothing (Dubai 36, 92, 99) | the same numbers after a change is a bug until shown otherwise |
| A stale copy of another project's tool (community 16) | copy from the sibling's newest branch (WG `claude/sharp-shannon-y17qrc`, 1.0.7) |
| A drastic change unasked (Aragón 44) | propose with what it changes and costs; wait for a yes |
| A private build committed (RA 25) | `builds_private/`, `work/`, `third_party_private/` ignored |
