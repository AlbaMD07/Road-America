# R3 / Swofty 1.2.0: the bridges at LilSki's height (6 Dec 2026)

**The question:** do the bridges over the track now clear the cars as in LilSki's original? The user, on R2: "Two of
the bridges crossing the track from the sides that has ads (the cheese one and another one) are way too low; one of
them is literally on the track". Everything else is R2's (`builds/r2/NOTES.md`). Private build, for the user's own use.

## 1. The files

| File | Bytes | sha256 |
|---|---|---|
| `Road America - 1.2.0_PRIVATE.swoftyaddon` (joined) | 469,647,176 | `25d46afc04d4455fb5e6fc71c2680dd30c93f96aef866b1b4880bf09187f3ea6` |
| `.part0` | 419,430,400 | `750c1c8df94b21115bca1b246acafbb51ce010dcd66c673323d70f3c3cc2d952` |
| `.part1` | 50,216,776 | `6e73ecc9f4b8824ef0a398e02d565f6e9cb37b2aef4050700feb941798661d15` |
| `road_america.erp` inside | 469,586,939 | `d71d633e3ee11b824f852d60ea0093ed43e55135ad9d988cd8c459c83f31f777` |

## 2. Join and check (Windows)

    copy /b "Road America - 1.2.0_PRIVATE.swoftyaddon.part0" + "Road America - 1.2.0_PRIVATE.swoftyaddon.part1" "Road America - 1.2.0_PRIVATE.swoftyaddon"
    certutil -hashfile "Road America - 1.2.0_PRIVATE.swoftyaddon" SHA256

The hash must read `25d46afc…3ea6`. Remove R2 (1.1.0) from Swofty first: they share the code `road_america`.

## 3. What changed from R2 (lesson 27)

LilSki's physics carries the service roads over the track as road surfaces on the bridges (4.5-5.1 m up). Two
height-matching steps took the top surface as his ground, so they pulled the bridges down and raised the verges under
them. Both now compare the layer nearest ours (`tg_run.py`, `ground_ac.py`); the ground changed only at the four
bridges.

Lowest point of each bridge over the race road (m above the collision):

| Bridge | R2 | R3 |
|---|---|---|
| Sargento (cheese ads, s 1,580) | 3.02 | 4.85 |
| Speedville (s 3,410) | 2.71 | 4.10 |
| Corvette (s 2,530) | 5.93 | 6.37 |
| Continental (s 3,997) | 5.01 | 5.01 |

Sargento across the road (1 m bins, -8..+8 m): R2 0.2-3.9 m, R3 3.3-5.1 m (LilSki's 4.2-5.2 m over the road).

## 4. Gates (all passed)

Lint 0 fail (`collision.cells` 995, `collision.steps` 220 (R2 224), `scene.seating` 34,190 objects PASS). Pace gate
83.99 / 98.89 s (-0.00%), spike 13.2 km/h, fom_car 0.97 / within 5 m, pkg_audit, origin, ship-code rename.

## 5. To test in game

The Sargento and Speedville bridges: clear overhead, nothing at road height. The verges and run-off under the four
bridges sit lower than in R2 (by up to 2.3 m, to LilSki's ground).
