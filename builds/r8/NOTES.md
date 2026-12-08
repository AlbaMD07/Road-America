# R8 / Swofty 1.7.0: the zones and fixtures EA's tracks have (8 Dec 2026)

**The question:** does Road America now carry what EA's Bahrain carries for a career weekend: audio turn cues, crowd
reactions, AI overtaking limits, tyre and pit lockup events, no rain inside the garages, no Bahrain sponsor? From the
career audit (`docs/reviews/RA_CAREER_AUDIT.md`). Everything else is R7's: R7's own values and db.sets. Private build.

| File | Bytes | sha256 |
|---|---|---|
| `Road America - 1.7.0_PRIVATE.swoftyaddon` (joined) | 451,494,898 | `6f4af1b3a7c4201762353efb9800ca82090f9a5529afe67e709ec23d895be37b` |
| `.part0` | 419,430,400 | `d758958534512871972e7de53c11263813a8faefbed62311ae62e443e86db69d` |
| `.part1` | 32,064,498 | `46ed8ca125217fa084b3ece94ccdff7246cbe869a96719a423952c3014af7f9c` |

    copy /b "Road America - 1.7.0_PRIVATE.swoftyaddon.part0" + "Road America - 1.7.0_PRIVATE.swoftyaddon.part1" "Road America - 1.7.0_PRIVATE.swoftyaddon"
    certutil -hashfile "Road America - 1.7.0_PRIVATE.swoftyaddon" SHA256

Remove R7 (1.6.0) from Swofty first (same code `road_america`).

**What changed (lesson 34):**
- **Track markup, by Bahrain's rule on Road America's corners** (`markup_ea.py`):
  - 55 visually-impaired turn-assist cues: an approach narration per corner complex, then entrance, apex and exit;
  - 4 crowd-excitement zones on the biggest stands (Moraine Sweep/T5, the start-finish straight, T8, T1);
  - 2 AI overrides that limit overtaking: Hurry Downs (T6-T8) and Canada Corner to Bill Mitchell Bend (T12-T13);
  - the tyre-fault zone (blowout chance 0.05) and the pit-entry lockup zone.
- **24 rain blockers**, two per garage, in Bahrain's own garage frame: nothing visible, no collision, rain only.
- **Canada Corner boards**: P Zero instead of Gulf Air, Bahrain's airline.

**Not changed:** the AI line and pace, collision, walls, layout, the manifest values (R7's).

**Gates:** lint 14 pass / 6 warn / 0 fail (as R6); pace 83.99 / 98.89 s (-0.00%); spike 13.2 km/h; fom_car;
pkg_audit; origin -5 m. Ship gates: dbcheck 0 problems; opcheck 292 / 292; swofty.json shape PASS.

**To check in game:** a wet session's garage view; the T6-T8 AI behaviour in a race (overtakes limited there, which may
help the R3 T6 offs); the Canada Corner boards.
