# R9 / Swofty 1.8.0: an engineer on every pit-wall stand, none without one (9 Dec 2026)

**The question:** does every mode now seat EA's pit-wall engineers on its own team stands, one per stand, as Bahrain
does? From the pit-lane audit (`docs/reviews/RA_CAREER_AUDIT.md`, Brno lesson 41). Everything else is R8's. Private build.

| File | Bytes | sha256 |
|---|---|---|
| `Road America - 1.8.0_PRIVATE.swoftyaddon` (joined) | 451,502,225 | `3c0c72f61018d715378ede93719fee42f6828b2f92e1a5a420cc2796f8530645` |
| `.part0` | 419,430,400 | `39bd2ff0c1aa0dfa71128438a624927c0dc29e78ccd1b6b46ef56f3e22ac3969` |
| `.part1` | 32,071,825 | `7e0f4a3cdc452de42c5978187478b6d283ccc9330f15a4b5c287f60d0e10b69d` |

    copy /b "Road America - 1.8.0_PRIVATE.swoftyaddon.part0" + "Road America - 1.8.0_PRIVATE.swoftyaddon.part1" "Road America - 1.8.0_PRIVATE.swoftyaddon"
    certutil -hashfile "Road America - 1.8.0_PRIVATE.swoftyaddon" SHA256

Remove R8 (1.7.0) from Swofty first (same code `road_america`).

**What changed (lesson 35, `tools/roadam/visual/pitwall_ra.py`, report `pitwall.json`):**
- R8's one shared layer of 12 engineers (two of them on no stand in the 2025 and story modes) is replaced by one layer
  per mode with Bahrain's engineers of that mode, one per stand: 2025 10, 2026 11, 2026 My Team 12, 2025 My Team 11,
  classic 11, story 11, all matched to their team's Bahrain engineer, 0.91-1.01 m in front of the pit wall.

**Not changed:** the stands and pit-board crew (their backs were already 0.31-0.67 m clear of the wall: lesson 35), the
AI line and pace, collision, walls, layout, the manifest values.

**Gates:** lint 14 pass / 6 warn / 0 fail (as R8); pace 83.99 / 98.89 s (-0.00%); spike 13.2 km/h; fom_car;
pkg_audit; origin -5 m. Ship gates: dbcheck 0 problems; opcheck 292 / 292; swofty.json shape PASS.

**To check in game:** the pit-wall engineers in a 2026 career weekend and a 2025 (or story) session: one on each
stand, none standing where there is no stand.
