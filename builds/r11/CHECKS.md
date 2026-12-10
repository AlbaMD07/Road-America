# R11 manual gate records (Dubai `trackgates.py`, config `road_america.json`)

Each line names the build and the gate, says what was measured, and gives the number. A check that measured nothing
says so.

- r11 G1: resource diff against R10 (`work/a1/h_r10/trackinfo/package` vs `h_r11/ads/package`), sha256 per resource:
  4,097 -> 4,097 resources; 46 changed, 0 added, 0 removed. Changed: the ground (TerrainRes 2, GfxBufferRes 17, TM 1:
  his_meet, the apron's cover case, the LTROAD cut, the 0.25 m backstop), the placements seated on it (WOInstances 11,
  CrowdPlacement 1) and the 14 textures made F1-only (GfxSurfaceRes 14, `ads_ea`). The AI records, AI spline and
  collision (TRN) are byte-identical to R10's: a visual build.
- r11 G2: the AI line was not solved again: the AI records are byte-identical to R10's (pace gate 83.99 s, -0.01 %).
- r11 G8: `pace/car_model.json` verdict: EA's car model, all seven types (as R10).
- r11 G9: `pace/margin3.txt`: 5,822 points, free asphalt min 1.4 m, median 3.0 m, 0 under 1.4 m (as R10).
- r11 G12: braking against EA's: worst cell 5.1 % (pass mark 5 %), the same as R9 and R10; AI left alone (not asked).
- r11 G13: the one corner zone with no brake line (s 2,195-2,265; WG 26) is still there: AI left alone, as R10.
- r11 G14: AI levels unchanged from R10 (records byte-identical); lint ai.pace PASS (braking at most 1.22 of the car's
  limit); spike 13.2 km/h.
- r11 G16: the braking cue was not re-run: cue shifts carried from R9; pace gate PASS.
- r11 G17: `markupfix.log`: PASS markup gate.
- r11 G19: pit paths not changed in this build (collision byte-identical to R10's); R10's `pit_system.py` record holds
  (25 paths, the 3 lips of RA 33). Not measured again.
- r11 G20: `functional.log` written as R10's; the functional objects were not changed.
- r11 G21: `qa/crowd_ids.py` on the R11 package: 316 crowd zones, 15,787 members, 0 duplicate ids, 0 unplaced zones,
  largest zone 120 (0 over 120); 79 layers, largest speedtrees_b 9,599 items (0 over 9,600). Grandstand 15,011, podium
  624, marshal 152 (the stands' crowd is seated by the ground, which this build moved).
- r11 G25: menu pictures: no UI resource changed; the `ui` folder is R10's. Not looked at again this build.
- r11 G6 (lint, all checks measuring): lint 15 pass / 5 warn / 0 fail; `scene.stand_back` measured 0 of 0 (only EA
  grandstand models are seen), so G6 fails as in R10; `qa/stand_back.py` (RA 43) is the measurement on LilSki's stands: 33 stands (R10 32), 8 WARN (as R10).
