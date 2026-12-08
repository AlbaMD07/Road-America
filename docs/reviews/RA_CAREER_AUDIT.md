# Road America: career-readiness audit (8 Dec 2026)

Five read-only agents audited R6 (Swofty 1.5.0) against EA's Bahrain (the copy slot) and stock tracks, and against the
siblings (KMT, the only one on its own new code; Dubai; Aragón; Delhi). The user asked for "no stone unturned" and to
hear the findings before any action; on 8 Dec they approved going ahead with what is judged fit. Status per finding.

## Database and career (R7 fixes)
| Finding | Status |
|---|---|
| Addon had no db.set: Road America's values relied on the manifest alone | R7: 292 db.sets (lesson 32) |
| Career tables (specialist, tyre-wear scales, practice programmes, pit spline/slide, canned DNFs) computed but never shipped | R7 |
| 13 of 19 AI difficulty tables at Bahrain's times | R7: scaled per step from the same family's computed table |
| Second race's fuel (sprint feature race, F2 race 2) Bahrain's | R7 |
| Date (Bahrain's March/April), continent AsiaAndOceania, trophy, league text, trivia | R7: 21 June, Americas, Austin's trophy, own texts |
| Weather_0.states 2 (desert tracks only) | R7: 3, EA's majority elsewhere |
| Ship gates never ran (Aragón's file name) | R7: fixed and run |
| Tyres C1/C2/C3, grip 0.963 inherited without reason | kept with reason (AI level set on them, KMT H99); an A/B only with a race |
| Broadcast map video `bahrain.bk2` | kept: no Road America video exists |
| Daylight end 20:30 later than EA's latest (19:15) | kept: real sunset 20:36; sessions end before 18:00 |

## Weekend systems
| Finding | Status |
|---|---|
| No garage / pit-roof rain blockers (Bahrain 31; KMT's ambience drops them) | R8: 24, two per garage (the pit-roof boxes not copied: LilSki's building) |
| Markup lacks ai_override (3), turn-assist cues (44), crowd and excitement zones, tyre-failure and pit lock-up zones | R8: 55 cues, 4 crowd, 2 AI, fault, pit lockup |
| Straight-mode road decal uses EA's DRS decal (`core_drs_a_01`, 2026 is `_02`) | not changed: no Bahrain file here shows `_02` on it |
| No DRS boards/lines in 2025 worlds, no repeater lights or pit clock | open (nice to have) |
| Audio occlusion: no stand/building/bridge/hill zones | open (A/B by ear) |
| F2 worlds use the F1 garage sets | open (only if F2 is raced) |

## AI and race
| Finding | Status |
|---|---|
| R4's four brake lines (Carousel, T6, T14) never raced | needs the user's recorded race |
| Pit route within 1.5 m of a wall face at the entry; garages 1 and 20 paths cross steep faces | measured: lips of at most 0.21 m, no wall (lesson 33); a pit stop in game confirms |
| 8 of 85 pit gates > 0.1 m off the ground (12.5 % grade) | kept: at most 0.11 m; re-seating moves the AI line (a pace rebuild) for no measured symptom |
| Corner zone 3 (before T5) has no brake line (no EA file has an empty zone) | open: changes the AI line; with the race recording |
| pit_zones / Aragón's pit-lane checklist never run | run: lane in no main volume, all garages and boxes in the pit list, safety car 7.0 m off the route (lesson 33) |
| Braking cue never set by cue_auto (no cue tools in the repo) | open: copy Dubai's tools, then a drive |
| Straight-mode zone 3 opens ~20 m after T6's exit (hypothesis for the T6 offs) | read with the race recording |

## Visuals and performance
| Finding | Status |
|---|---|
| Gulf Air (Bahrain's airline) on the 5 Canada Corner brake boards | R8: P Zero |
| Two brake boards without their pair (T4, T12; left out near walls) | R8 |
| AO bake: triangle fans on open grass, no shade under trees | open: in-game look first |
| 27,478 trees (18x Bahrain) never measured for frame rate in a race | needs the user's in-game check |
| Steps up to 0.89 m on pit-lane surface at s 6,040-6,190 R | measured: the pit-entry lane's outer edge dropping to grass 3-4 m off the route (lesson 33); left |
| 22 MB rock texture for 4 boulders; Kunos board in the sign atlas; tarmac over kerbs at T1/T14 | open (small) |
| pkg_audit compares against the 36 MB Bahrain archive instead of the 155 MB one | tool fix |

## Already at EA's or the siblings' level
AI pace gate (-0.00 %), timing-line origin (-5 m), EA's car model (7 tables), fom_car, ERS caps, garages (24, facing
~12 deg), cameras (every count as Bahrain), podium, marshals (32), worlds (12, none missing), grid (22, 8 m), safety
car, flags (US flag correct), kerb colours, the EA ground (R5/R6), lint 0 FAIL at 995 cells.
