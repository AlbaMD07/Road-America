# Gates: Road America r10

Run 2026-12-10T07:12:17 from `/home/user/Dubai-gates-main/tools/gates/configs/road_america.json`

| Gate | Name | Verdict | Detail |
|---|---|---|---|
| G1 | Build diff | MANUAL | recorded: - r10 G1: resource diff against R9 (`work/a1/h_r9/markup/package` vs `h_r10/trackinfo/package`), sha256 per resource: |
| G2 | Cache key | MANUAL | recorded: - r10 G2: the AI line cache key (`run_pace.sh` step 2): sha256 of the asphalt edges the solve reads |
| G3 | Extent and tiles | PASS | PASS trackinfo |
| G4 | Integrity | PASS | 1 lint checks read |
| G5 | Textures | PASS | tex_gate: 4406 texture references in materials, 0 textures missing |
| G6 | Lint, all checks measuring | **FAIL** | 15 pass / 20 lint checks read: scene.stand_back not measured: 0 of 0 grandstands with part of the lap within 160 m behind them |
| G7 | Collision | PASS | 3 lint checks read |
| G8 | Car model | MANUAL | recorded: - r10 G8: `pace/car_model.json`: all seven AI table types EA's (AIAcceleration 38, AIBraking 38, AICornering 38, |
| G9 | Line | MANUAL | recorded: - r10 G9: `pace/margin3.txt`: 5,822 points, free asphalt min 1.4 m, median 3.0 m, 0 under 1.4 m, blocking surfaces |
| G10 | Origin | PASS | PASS origin median |
| G11 | fom_gate | PASS | PASS |
| G12 | Braking | MANUAL | recorded: - r10 G12: braking against EA's after two passes: worst cell 5.1 % (pass mark 5 %), the same 5.1 % as R9. Over the |
| G13 | Lines per corner | MANUAL | recorded: - r10 G13: `method_audit` lines_per_corner {0: 1, 1: 14, 2: 1}: **one corner zone with no brake line** (zone 3, |
| G14 | Level | MANUAL | recorded: - r10 G14: AI levels: stock ratio after levelling 1.002 (difficulty 0) and 0.998 (2) of EA's; method_audit max |
| G15 | Pace and spikes | PASS | PASS pace gate |
| G16 | Cue | MANUAL | recorded: - r10 G16: the braking cue was not re-run: cue shifts carried from R9 (`cue_auto`), pace gate PASS (83.99 s, -0.01 %), |
| G17 | Markup | MANUAL | recorded: - r10 G17: `markupfix.log`: PASS markup gate (suggested gear 150 m before braking in every zone, no drl zone across |
| G18 | Pit lane | PASS | PASS pitvol: 41 pit objects, 0 in the main list |
| G19 | Garage paths | MANUAL | recorded: - r10 G19: KMT `pit_system.py` (HEAD) on the R10 package: paths_checked 25; 3 flagged (AI pit route 6 points at |
| G20 | Functional objects | MANUAL | recorded: - r10 G20: `functional.log`: start lights, pit-exit light, 80 sign and end sign placed (EA's working objects); stock |
| G21 | Bulk content | MANUAL | recorded: - r10 G21: `qa/crowd_ids.py` on the R10 package: 302 crowd zones, 15,251 members, 0 duplicate ids, 0 unplaced |
| G22 | Reachable scenery | PASS | 1 lint checks read |
| G23 | Seating | PASS | 1 lint checks read |
| G24 | Package | PASS | PASS pkg_audit |
| G25 | UI art | MANUAL | recorded: - r10 G25: menu pictures: no UI resource in the R9 -> R10 diff and the `ui` folder identical; the six were decoded and |
| G26 | Database | PASS | 940 values checked, all strings / "problems": 0 / "problems": [] |
| G27 | Swofty shape | PASS | swofty.json track.road_america 1.9.0, 7 files |
| G28 | Git hygiene | PASS | 209 tracked files checked, none private |
| G29 | The checklist | PASS | 35 rows, decided 1, done 33, needs 1 |
