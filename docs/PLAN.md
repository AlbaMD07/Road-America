# Road America: plan

## 1. Where we are (5 Dec 2026)

- **Received:** LilSki's AC Road America 1.0 and the user's game files (`data/source.json`).
- **Decided:** ship code `texas_nat` (build code `roadame`); donor Bahrain; the method and tools of MotorLand Aragón
  0.55 (the most recent AC port, whose chain builds from Bahrain's own files); names in `tracks/road_america/build.json`.
- **Done (Phases 0-2, no package yet):** `docs/reviews/RA_SOURCE.md`. Geometry from LilSki's layout, his 31 kerb runs
  and his pit wall; trackgen road; the ground collision at 969 cells with 0 holes and 0 steps.
- **Blocked:** the assembly needs the user's Autopolis 1.1.5 package (`source/GAME_FILES.md`).

## 2. Needed from the user

| # | What | Why |
|---|---|---|
| 1 | **Autopolis 1.1.5** (Sviter's package, the zip the user gave Aragón), on Drive with "anyone with the link" | KMT's route4/route5 copy six shared EA resources from it and follow its layout; without it no package can be assembled |
| 2 | LilSki's permission, or the decision to keep the track private | "Release to the public": his art can't be published without it. Without permission the builds stay `*_PRIVATE.zip`, or a clean room (Dubai's `docs/CLEAN_ROOM.md`) replaces every one of his assets first |
| 3 | A fresh `gamedatabases.2025.bin` (after the newest installs, e.g. Delhi) | confirm `texas_nat` is still free (`dbcheck`, `opcheck`) |
| 4 | Confirm the names: "Road America Grand Prix", short "Road America", acronym "RAM", 47 laps, 14 corners; the lap record line (left "-" rather than risk a wrong figure) | menu texts |
| 5 | Later: a drive braking at red, and a race at difficulty 60, recorded | the cue and race-AI checks (constitution Phases 5-6) |

## 3. Build order (each build runs the constitution's gates, §10)

1. **R1, "does it load, drive and pit under `texas_nat`?"** Adapt the rest of `tools/roadam` (README's list), the
   scenery import (LilSki's ground, buildings, bleachers; EA barriers on every collision wall), the walls stage with
   the shipped collision ≤ 1,000 cells, assembly through KMT's routes, worlds for every mode, EA garages in the middle
   of his boxes, the podium at his victory circle, the US flags, the Swofty addon with every value a string and a
   `db.set`, the ship-code rename. Gates: lint, pkg_audit, origin_test, dbcheck/opcheck.
2. **R2, "the AI at EA's standard":** EA's car model byte-checked, the line solved at 1.5 m, records re-timed from the
   timing line (every package, `fom_car` too), EA braking, packages, slider and `lb_min_time` from own records, ERS
   (race cap 9.14 MJ; qualifying net zero), pit loss, the pace reference recorded.
3. **R3, "the cue and line display":** `cue_auto` on lapsim's braking points, `drl` and gear zones, brake boards at
   the heavy stops (T1, T5, T8, T12, T14), the overtake points.
4. **R4, scenery polish** from the user's look in game.
