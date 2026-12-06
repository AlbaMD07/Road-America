# R2 / Swofty 1.1.0: every tree, Low-Medium downforce (6 Dec 2026)

**The question:** do all of LilSki's trees as EA trees keep the track's quality (frame rate, look)? The user, 6 Dec:
"All 27,482 trees if possible without affecting the track quality. Garages: keep what looks best and works best as
well. Downforce: low-medium". Everything else is R1's (`builds/r1/NOTES.md`). Private build, for the user's own use.

## 1. The files

| File | Bytes | sha256 |
|---|---|---|
| `Road America - 1.1.0_PRIVATE.swoftyaddon` (joined) | 469,588,627 | `984f378c1e55face40c1ef7b9d6305e87af4ab45f34424a051277ac29a899075` |
| `.part0` | 419,430,400 | `0527a7daae41fa58aaffbb88ed5513201826a082878068c32a56a594267f96c8` |
| `.part1` | 50,158,227 | `caef929c59ccd4f3788d2f90e4600497c88260ef3586816e10a5e7d6ab32a9a0` |
| `road_america.erp` inside | 469,528,749 | `e02f32f603fc02b3f672cdfb40b9be63d77babed388f0f63100fcc661fe097a5` |

## 2. Join and check (Windows)

    copy /b "Road America - 1.1.0_PRIVATE.swoftyaddon.part0" + "Road America - 1.1.0_PRIVATE.swoftyaddon.part1" "Road America - 1.1.0_PRIVATE.swoftyaddon"
    certutil -hashfile "Road America - 1.1.0_PRIVATE.swoftyaddon" SHA256

The hash must read `984f378c…9075`. Remove R1 (1.0.0) from Swofty before adding this one: they share the code
`road_america`.

## 3. What changed from R1

| Item | R1 | R2 |
|---|---|---|
| Trees | 1,550 EA broadleaf (LilSki's 27,482 thinned to Bahrain's count) | 27,448: every one of his 27,482 positions, less 4 within 6 m of the edge and 30 a car can reach (Dubai's drop_reachable) |
| Tree layers | `speedtrees` | `speedtrees` 9,571, `_b` 9,599, `_c` 8,278 (EA's largest layer: 9,603) |
| Downforce text in the menu | Low | Low-Medium (`downForceLevel` stays `low`: the game has no step between) |
| Garages | EA's set behind LilSki's boxes | unchanged (what works: pit stops, garage scenes, the 12th team) |

## 4. Gates (all passed)

Lint 14 pass, 6 warn, 0 fail (`scene.drivable` now passes: no tree in reach; `scene.seating` 34,190 objects, none
floating or buried). Pace gate 84.00 / 98.89 s (+-0.00%), spike 13.2 km/h, fom_car 0.97 / within 5 m, pkg_audit,
origin, ship-code rename 597 resources / 0 broken references.

## 5. To test in game

1. Frame rate round the lap, above all through the woods (T5-T8, the Kink, Canada Corner). If it drops, `RA_TREES_MAX=1550`
   gives R1's trees back; a middle count is one number.
2. The menu's downforce line reads "Low-Medium".
