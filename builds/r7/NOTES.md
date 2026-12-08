# R7 / Swofty 1.6.0: Road America's own values reach the game (8 Dec 2026)

**The question:** does the career weekend run on Road America's own data instead of Bahrain's clone? Found by the
career-readiness audit (five read-only agents, 8 Dec; `docs/reviews/RA_CAREER_AUDIT.md`). The track archive is R6's,
byte for byte (`road_america.erp` sha256 `819bc771…526d`): only the addon's steps and manifest changed. Private build.

| File | Bytes | sha256 |
|---|---|---|
| `Road America - 1.6.0_PRIVATE.swoftyaddon` (joined) | 451,492,608 | `6a7d8f5f3826ed39d896397a063ad7cdc253ff5a3f05e567d2486f4127f02c3d` |
| `.part0` | 419,430,400 | `91a7fcce36e12122f2459339de94cfbf249bd1c1dbcadabd5e2c1b70184e261b` |
| `.part1` | 32,062,208 | `8256fdcb97966e76241d9180863a2bbac811ca9bc8d55221a49f449d386e8478` |

    copy /b "Road America - 1.6.0_PRIVATE.swoftyaddon.part0" + "Road America - 1.6.0_PRIVATE.swoftyaddon.part1" "Road America - 1.6.0_PRIVATE.swoftyaddon"
    certutil -hashfile "Road America - 1.6.0_PRIVATE.swoftyaddon" SHA256

Remove R6 (1.5.0) from Swofty first (same code `road_america`). Back up career saves.

**What changed (lesson 32):**
- R1-R6 shipped only `track.add` and 14 texts: every value rode in the manifest alone. R7 ships 292 `db.set` steps and
  22 texts, the shape KMT shipped on its own new code (`kuwaitm`, H97-H99), as Dubai lesson 114 asks:
  - the Track row (97): every track value, mirrored;
  - the career tables (188): specialist objectives, the three tyre-wear scales, practice programmes 2025/2026, pit
    spline and slide, canned DNFs, all from `tracks/road_america/career.json` (Road America's, computed in R1 and
    never shipped);
  - trivia (7) and the league text: Road America's own.
- **AI tables:** the 13 packages R6 left at Bahrain's times (e.g. F1 2026 equal performance, top step 84.66 s) now take
  Bahrain's x Road America/Bahrain per step of the computed package of the same family (top step 92.6 s). The F1 2026
  table the race uses is unchanged.
- **Track row:** continent Americas (was AsiaAndOceania), trophy as Austin's, weather states 3 (EA's majority outside the
  desert tracks; Bahrain 2).
- **Every data set:** weekend 21 June (Bahrain's March/April dates before); trophy; the second race's fuel (sprint
  weekend feature race 81.3 -> 75.6 kg in 2026, F2 race 2 86.5 -> 84.0 kg), scaled as the first race's.
- **Kept, with reasons** (`own_values_report.json`): tyres C1/C2/C3, presets and grip 0.963 (the AI's level was set on
  them, KMT H99); the broadcast map video (no Road America one exists); the stat id (Swofty's).

**Gates:** the archive's are R6's (lint 14/6/0, pace -0.00%, origin, fom, pkg_audit). Ship gates, run for the first time
(lesson 32): dbcheck 0 problems; opcheck 292 of 292 steps resolve (on Bahrain's rows, which activation clones);
swofty.json shape PASS.

**To check in game:** the weekend date (21 June) in the weekend menu; the loading-screen trivia; the lap count (46) and
fuel in a sprint weekend's feature race. If Swofty refuses the addon at activation, R6 (1.5.0) is the fallback and the
error text tells which step.
