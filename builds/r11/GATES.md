# Gates: Road America r11

Run 2026-12-10T15:59:09 from `/home/user/Dubai-gates-main/tools/gates/configs/road_america.json`

| Gate | Name | Verdict | Detail |
|---|---|---|---|
| G1 | Build diff | MANUAL | recorded: - r11 G1: resource diff against R10 (`work/a1/h_r10/trackinfo/package` vs `h_r11/ads/package`), sha256 per resource: |
| G2 | Cache key | MANUAL | recorded: - r11 G2: the AI line was not solved again: the AI records are byte-identical to R10's (pace gate 83.99 s, -0.01 %). |
| G3 | Extent and tiles | PASS | PASS trackinfo |
| G4 | Integrity | PASS | 1 lint checks read |
| G5 | Textures | PASS | tex_gate: 4406 texture references in materials, 0 textures missing |
| G6 | Lint, all checks measuring | **FAIL** | 15 pass / 20 lint checks read: scene.stand_back not measured: 0 of 0 grandstands with part of the lap within 160 m behind them |
| G7 | Collision | PASS | 3 lint checks read |
| G8 | Car model | MANUAL | recorded: - r11 G8: `pace/car_model.json` verdict: EA's car model, all seven types (as R10). |
| G9 | Line | MANUAL | recorded: - r11 G9: `pace/margin3.txt`: 5,822 points, free asphalt min 1.4 m, median 3.0 m, 0 under 1.4 m (as R10). |
| G10 | Origin | PASS | PASS origin median |
| G11 | fom_gate | PASS | PASS |
| G12 | Braking | MANUAL | recorded: - r11 G12: braking against EA's: worst cell 5.1 % (pass mark 5 %), the same as R9 and R10; AI left alone (not asked). |
| G13 | Lines per corner | MANUAL | recorded: - r11 G13: the one corner zone with no brake line (s 2,195-2,265; WG 26) is still there: AI left alone, as R10. |
| G14 | Level | MANUAL | recorded: - r11 G14: AI levels unchanged from R10 (records byte-identical); lint ai.pace PASS (braking at most 1.22 of the car's |
| G15 | Pace and spikes | PASS | PASS pace gate |
| G16 | Cue | MANUAL | recorded: - r11 G16: the braking cue was not re-run: cue shifts carried from R9; pace gate PASS. |
| G17 | Markup | MANUAL | recorded: - r11 G17: `markupfix.log`: PASS markup gate. |
| G18 | Pit lane | PASS | PASS pitvol: 41 pit objects, 0 in the main list |
| G19 | Garage paths | MANUAL | recorded: - r11 G19: pit paths not changed in this build (collision byte-identical to R10's); R10's `pit_system.py` record holds |
| G20 | Functional objects | MANUAL | recorded: - r11 G20: `functional.log` written as R10's; the functional objects were not changed. |
| G21 | Bulk content | MANUAL | recorded: - r11 G21: `qa/crowd_ids.py` on the R11 package: 316 crowd zones, 15,787 members, 0 duplicate ids, 0 unplaced zones, |
| G22 | Reachable scenery | PASS | 1 lint checks read |
| G23 | Seating | PASS | 1 lint checks read |
| G24 | Package | PASS | PASS pkg_audit |
| G25 | UI art | MANUAL | recorded: - r11 G25: menu pictures: no UI resource changed; the `ui` folder is R10's. Not looked at again this build. |
| G26 | Database | PASS | 940 values checked, all strings / "problems": 0 / "problems": [] |
| G27 | Swofty shape | PASS | swofty.json track.road_america 2.0.0, 7 files |
| G28 | Git hygiene | PASS | 217 tracked files checked, none private |
| G29 | The checklist | PASS | 39 rows, decided 1, done 36, needs 2 |
