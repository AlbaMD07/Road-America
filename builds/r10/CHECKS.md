# R10 manual gate records (Dubai `trackgates.py`, config `road_america.json`)

Each line names the build and the gate, says what was measured, and gives the number. A check that measured nothing
says so.

- r10 G1: resource diff against R9 (`work/a1/h_r9/markup/package` vs `h_r10/trackinfo/package`), sha256 per resource:
  4,025 -> 4,097 resources; 147 changed, 72 added, 0 removed. Changed: the AI records and ERS / fuel tables
  (VPTimes 36, ERSUseGran 33, FuelBurnGran 36, AISplineData 1: the line re-solved, pace -0.01 %), the ground and
  scenery the audit fixed (GfxBufferRes 14, GfxMaterialRes 8, WOInstances 13, TerrainRes, TRN~, TM, TS), the crowd
  (CrowdPlacement 1: the podium crowd's feet) and the track info (TrackInfoBinary 1, RA 42). Added: EA's barrier end
  pieces (GfxMeshRes 18, GfxModelRes 4, ModelProxyRes 4 and their buffers, surfaces, textures). Nothing outside the
  build's declared changes (ground, grass, barriers, bleachers, crowd, track info).
- r10 G2: the AI line cache key (`run_pace.sh` step 2): sha256 of the asphalt edges the solve reads
  (`gamedata_asph/*.csv` + `asph_raw.npy`), first 20 hex, not the empty hash. R10's edges differed from R9's (the
  collision was re-cut by apron_meet), so the line was solved again: pass 1 had 52 points under 1.4 m (cache cleared),
  pass 2 0 (free asphalt min 1.4 m).
- r10 G8: `pace/car_model.json`: all seven AI table types EA's (AIAcceleration 38, AIBraking 38, AICornering 38,
  AICruising 38, ERSBoost 33, AIThrottle 38, AIVPChar 36 the same; differ 0; no EA source 0).
- r10 G9: `pace/margin3.txt`: 5,822 points, free asphalt min 1.4 m, median 3.0 m, 0 under 1.4 m, blocking surfaces
  none. Curvature modifiers 0.92-1.23 (EA's 0.81-1.50; `method_audit`).
- r10 G12: braking against EA's after two passes: worst cell 5.1 % (pass mark 5 %), the same 5.1 % as R9. Over the
  mark by 0.1 %. AI pace is left alone in this build (the user's instruction for R10); recorded, not fixed.
- r10 G13: `method_audit` lines_per_corner {0: 1, 1: 14, 2: 1}: **one corner zone with no brake line** (zone 3,
  lap s 2,195-2,265; its line sits at s 2,364, inside zone 4, which holds two). EA's 28 tracks never have 0. The same
  fault as Watkins Glen lesson 26 (keep_zones attaches a stray line to the nearest zone edge). Found in R10's audit,
  not fixed: the fix moves an AI corner zone, so it waits for the user (AI left alone in this build).
- r10 G14: AI levels: stock ratio after levelling 1.002 (difficulty 0) and 0.998 (2) of EA's; method_audit max
  record step 13.2 km/h at sample 449, 0 records past it; lint ai.pace PASS (braking at most 1.22 of the car's
  limit, 0 records past 1.3 / 4). EA's p10-p90 per step was not measured separately.
- r10 G16: the braking cue was not re-run: cue shifts carried from R9 (`cue_auto`), pace gate PASS (83.99 s, -0.01 %),
  spike 13.2 km/h. No confirmed corner's red measured this build: not measured.
- r10 G17: `markupfix.log`: PASS markup gate (suggested gear 150 m before braking in every zone, no drl zone across
  the line, pit entry off the race road).
- r10 G19: KMT `pit_system.py` (HEAD) on the R10 package: paths_checked 25; 3 flagged (AI pit route 6 points at
  pit entry, garages 1 and 20): the same lips RA 33 measured (at most 0.21 m within 1.5 m of the route, no wall), not
  walls. F1Garage 12, PitBox 12, PitGarage 24, no path without a box.
- r10 G20: `functional.log`: start lights, pit-exit light, 80 sign and end sign placed (EA's working objects); stock
  functional objects 107 (marshals and pit-board crew among them, Bahrain's). Start lights' distance to pole not
  re-measured this build (unchanged since R8).
- r10 G21: `qa/crowd_ids.py` on the R10 package: 302 crowd zones, 15,251 members, 0 duplicate ids, 0 unplaced
  zones, largest zone 120 (0 over 120); 79 layers, largest speedtrees_b 9,599 items (0 over 9,600). Crowd members:
  grandstand 14,479, podium 624, marshal 148.
- r10 G25: menu pictures: no UI resource in the R9 -> R10 diff and the `ui` folder identical; the six were decoded and
  looked at in R1 (RA 13). Not looked at again this build.
- r10 G6 (lint, all checks measuring): lint 15 pass / 5 warn / 0 fail on the R10 package; `scene.stand_back` measured
  0 of 0 (lint sees only EA grandstand models; Road America's are LilSki's): not measured by lint, so G6 fails.
  Measured instead by `qa/stand_back.py` on his stands by their seated crowd: 32 stands, 8 WARN (RA 43).
