# R1 / Swofty 1.0.0: Road America's first build (6 Dec 2026)

**The question:** does Road America load and drive in game as a stock track does: the track, the AI's pace and ERS,
the pit lane (in, box, garage, out), the start and the podium? Private build, for the user's own use only.

Code `road_america` (its own code, the user, 6 Dec). Names: Road America / Road America Grand Prix / Elkhart Lake /
United States / RAM; 14 corners, 6.515 km, clockwise; 46 laps (299.7 km, the user's 305 km cap).

## 1. The files

| File | Bytes | sha256 |
|---|---|---|
| `Road America - 1.0.0_PRIVATE.swoftyaddon` (joined) | 468,216,086 | `a0ff6a6a765c3a1286f1ff8967a768d715614015dd72b1557437d3ec86ea4f46` |
| `.part0` | 419,430,400 | `d3bd7c82e7021bfa31ae6e67d71536dd74f7c034dff442050dd41e911dc5b051` |
| `.part1` | 48,785,686 | `d12844dd95ef0b19d73774599e2702192a44ab7d663a067966fdc71793450303` |
| `road_america.erp` inside | 437 MB | `0c5f9c12d0eaf1e6235d5c2ca0f5e9f9aeaeadebd065f0a6ac3c40df550e0376` |

## 2. Join and check (Windows)

    copy /b "Road America - 1.0.0_PRIVATE.swoftyaddon.part0" + "Road America - 1.0.0_PRIVATE.swoftyaddon.part1" "Road America - 1.0.0_PRIVATE.swoftyaddon"
    certutil -hashfile "Road America - 1.0.0_PRIVATE.swoftyaddon" SHA256

The hash must read `a0ff6a6a…4f46`.

## 3. The base

- LilSki's Road America 1.0: `lilski_road_america_1.0.7z` `d8746eb1…e115`.
- The user's game files `Dubai_game_files.zip` `9a4cf336…ef5c`; database `gamedatabases.2025.bin` (17 Nov) `2db2c235…e0cf`.

## 4. Gates and checks (all passed before the zip)

| Check | Result |
|---|---|
| Lint | 13 pass, 7 warn, 0 fail |
| Collision | 995 cells (limit 1,000); no track or pit-lane holes |
| AI pace gate | top-step lap 84.00 s, median 98.89 s (reference r1; level = the stock tracks' median ratio) |
| Spike gate | largest one-sample step 13.2 km/h (limit 40) |
| Generic car (fom_car) | corner speed at most 0.97 of McLaren's, braking within 5 m (both packages); EA's Bahrain 0.97 |
| Timing-line origin | median -5 m (gate +-10) |
| EA braking by difficulty | worst 4.997% (pass mark 5%): hardest step, ERS off, light car, 5% gentler than EA's |
| AI gates on the ground | 541 / 541 |
| pkg_audit | pass |
| Ship-code rename | 597 resources, 12 worlds, 0 broken references |

ERS: race harvest cap 9.14 MJ (1.42 MJ/km x 6.439 km), qualifying 7.4 MJ (the net-zero rule's cap); overtake
detection 0.8898, activation 0.9072 of the lap. Pit loss 23.2 s (Bahrain 18.4), pit stop times 30 / 35 s.

## 5. Lint warnings, as they stand

- `trackspace.reach` 67 m2 within 25 m (was 2,429 m2 before lesson 22's pit-list fix).
- `collision.steps`: 224 steps over 0.15 m, none over 0.25 m away from the pit lane. They are LilSki's ground beside
  the pit entry lane (track s 6,016-6,190, 20-23 m right of the centre, up to 0.89 m): measured now that the pit
  list covers that ground (it was in no list before). Off the lane's asphalt; to look at if a car is driven there.
- 3 trees inside the track space with no barrier, 30.6 m2 drawn over kerbs, 1 m of edge line jog, 21 hairline cracks.

## 6. What this build fixed on the way (lessons 20-24)

- Pit limiter ends 20 m before the lane meets the race road (was 31 m past it).
- The pit list covers the pit lane and garages (was a sliver on the pit wall: a car in the lane was in no list).
- The generic car runs at EA's level (was 11% slow).
- Crowd in EA's US colours (`texas` row: red, blue, black).

## 7. To test in game

1. A race weekend in career (the new code is the known risk: if it crashes, the fallback is a free stock code).
2. Pit in during a race: entry, box, out; drive out of the garage in practice.
3. The start lights and the podium on LilSki's Victory Circle stage.
4. The AI's pace on laps 2-5 of a race, and ERS.
