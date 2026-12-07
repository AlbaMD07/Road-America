# R4 / Swofty 1.3.0: brake lines where the AI ran off (7 Dec 2026)

**The question:** does the race AI stay on the track at T6, the Carousel and T14? From the user's R3 race recording
(`R3_RACE_TELEMETRY.md`; lesson 28). Everything else is R3's (`builds/r3/NOTES.md`). Private build, for the user's own use.

## 1. The files

| File | Bytes | sha256 |
|---|---|---|
| `Road America - 1.3.0_PRIVATE.swoftyaddon` (joined) | 469,661,626 | `db7cc35d273124f34ad4ec86fba41c1796ec4c206e0dba695b86fdcc809ac9ed` |
| `.part0` | 419,430,400 | `43670f30ec287fa46bb33158e4a0ce13a75d638421e9da799abf0b914e4c95d5` |
| `.part1` | 50,231,226 | `8dcacb07d3aa62eee3c9d62d1f73d05b6122f705f05b7d78fa589b683356e387` |
| `road_america.erp` inside | 469,601,026 | `4aa1bb4d37183ff084cf7d92ec221cad8e8cd727368a53ad9a6b88a73a66c969` |

## 2. Join and check (Windows)

    copy /b "Road America - 1.3.0_PRIVATE.swoftyaddon.part0" + "Road America - 1.3.0_PRIVATE.swoftyaddon.part1" "Road America - 1.3.0_PRIVATE.swoftyaddon"
    certutil -hashfile "Road America - 1.3.0_PRIVATE.swoftyaddon" SHA256

The hash must read `db7cc35d…c9ed`. Remove R3 (1.2.0) from Swofty first: they share the code `road_america`.

## 3. What the R3 race showed

| | AI | The user |
|---|---|---|
| Carousel exit, s 3,700-3,830 | 22 runs 15-24 m into the gravel (most stopped, 0-17 km/h) | on track every lap |
| T6 exit | 7 laps all four wheels off (14 runs over 1 m, 4-6 m) | on track |
| Speed through the Carousel (s 3,540-3,720) | 232-238 km/h, flat out | 224-231 km/h, lifting (throttle 0.6-0.85) |
| Fast corners against the pace record | 15-22 km/h over it | |
| Best lap | 1:40.667 (Sainz) | 1:38.718 |

T6, the Carousel and T14 had no brake line, and in a race the AI takes its corner speed from the brake lines (Dubai 64).

## 4. What changed from R3

Four brake lines, each in its own corner zone (the existing zones unchanged), with every team's curvature modifier at
0.92 (EA's range 0.81-1.50; Aragón 0.45's value for the same symptom):

| Line | Where | Corner zone (gates) |
|---|---|---|
| 45 | T6, s 2,831 | 184-190 |
| 64 | Carousel, s 3,549 | 240-246 |
| 67 | Carousel, s 3,672 | 251-257 |
| 105 | T14, s 5,406 | 376-382 |

Only the AI spline and the 38 brake-line settings files changed (4,032 resources compared with R3's); manifest and
everything else byte for byte R3's.

## 5. Gates (all passed)

Lint 14 pass, 6 warn, 0 fail (as R3). Pace gate 83.99 / 98.89 s (-0.00%), spike 13.2 km/h, fom_car 0.97 / within 5 m,
pkg_audit, origin, ship-code rename 597 resources.

## 6. To test in game

A race with the same settings as the R3 recording (please record it): do the AI cars still run off at the Carousel's
exit and T6? Their lap times should come down (no gravel trips) while the clean-lap pace stays about the same.
