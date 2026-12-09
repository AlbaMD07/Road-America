# Road America for F1 25 (2026 season pack): standing rules

A port of LilSki's Assetto Corsa "Road America" 1.0 (`source/SOURCE.md`) to F1 25, to EA's stock-track standard, by
the method of Dubai-Autodrome and MotorLand Aragón. The sibling repositories are checked out next to this one
(`../kuwait-f1-mod`, `../Dubai-Autodrome`, `../MotorLand-Aragon`, `../Buddh-F1`).
- **Never change anything in those repositories.** Run their tools in place, or copy them here (Article 12).
  `tools/roadam/` is a copy of Aragón's `tools/aragon/` (0.55), adapted file by file (`tools/roadam/README.md` says
  which are adapted and which still carry Aragón's values).
- KMT's toolchain is `vendor/kuwait-f1-mod`: an export of KMT commit `d5e2433` (the one Aragón 0.55 pins, so
  `kmt_run.py`'s hooks match it byte for byte), outside git. KMT HEAD (`750ca0b`, H103) is exported beside it for the
  newer audits (`pit_system.py`).

- **The method:** `docs/CONSTITUTION.md` (articles, phases with pass marks, the gates) and
  `docs/DUBAI_REPORT_LESSONS.md`. Aragón's `LESSONS_ARAGON.md` and `PITLANE_CHECKLIST.md`, Dubai's `LESSONS.md`,
  KMT's `LESSONS_LEARNED.md` / `LESSONS_COMMUNITY_TRACKS.md` and Delhi's `LESSONS_CHECKLIST.md` are read before every
  build. **When lessons conflict, the most recent wins, or the one with evidence** (the user, 5 Dec 2026). A finding
  counts only if it agrees with EA's stock tracks and files, or rests on a measurement or an in-game drive.
- **Ship code: `road_america`, its own code** (the user, 6 Dec 2026: "I want its own code"), as Delhi's `delhi`. A
  deliberate exception to KMT lesson 1 (a new code crashed career weekends): the risk is known and accepted; if a career
  weekend crashes, the code is the first suspect and the fallback is a free stock code checked against the user's
  database (`texas_nat` was: `data/code_survey.json`). Being new, every database row is cloned from the copy slot
  (`bahrain`), so every inherited value is set from Road America's own data. Build code `roadame` (7 letters =
  `bahrain`, KMT's builder renames byte for byte); `tools/roadam/shipcode.py` moves the code-bound resources to
  `road_america`. Codes the user's other tracks hold: `imola24` KMT, `miami24` Dubai, `paul_ricard` Aragón,
  `melbourne24` Mugello, `imola_prototype` Istanbul, `suzuka24` Autopolis, `bahrain24` Sepang, `portimao` / `sochi`,
  `delhi`.
- **A private build, for the user's own use only** (the user, 6 Dec 2026): `*_PRIVATE.zip`, never published.
- **Race distance: at most 305 km** (the user, 6 Dec): 46 laps of the official 6.515 km (299.7 km).
- **Deliverables:** the Swofty addon only, with Road America's own names (Road America, Road America Grand Prix,
  Elkhart Lake, United States, RAM). EGO only on request.
- **Third-party source.** LilSki's files and everything made from them stay out of git and out of public builds:
  builds are private (`*_PRIVATE.zip`). Only scripts, measurements and docs are committed. The
  source is in `third_party_private/` (git-ignored); its sha256 is in `data/source.json`.
- **Colours: never desaturate.** Keep the track's colours (kerbs, run-off paint, edge bands, logos, seats) as vivid as
  the source, or brighter.
- **Wear the hat of an OCD architect:** every off-track shape neat and deliberate.
- Cars stay 1.5 m from the white lines (`SHRINK_M = 1.5`).
- **The US flag:** 13 horizontal stripes, red at top and bottom; the blue canton with 50 white stars at the hoist,
  top left as the flag flies to the viewer's right.
- Split zips over 400 MiB, with the manifest at the zip root and a sha256 for every build. Always give the Windows
  `copy /b` join and `certutil` commands.
- No mesh simplification of the drawn world (the collision's own decimation is KMT's and is not scenery).
- **Never make a drastic change without confirming it first and explaining its implications** (walls, collision,
  layout, stands, removals). One build answers one question.
- Judge everything against EA's stock tracks and EA's own data, not against what the author did.
- AI pace records are laid out from the **timing line** (`vporigin.py`). Gate: `origin_test.py` median within ±10 m,
  every package including `fom_car` (Aragón 48).
- The AI car model is EA's (all seven table types), checked byte for byte before the line is solved.
- Don't ship a fix for a felt problem until a measurement differs from stock, predicts the symptom's direction and
  ranks the tracks as the user does; otherwise ask for a recording or offer an A/B.
- The braking cue is set by `cue_auto.py`; the user's in-game verdicts win over the sim. `pace_gate.py` passes before
  any zip.
- **Race pace comes from the AI records and brake lines, not the slider or `lb_min_time`** (Dubai 116–122, KMT tests
  1–3); `difficulty_ratio` is left alone.
- ERS: race harvest cap 1.42 MJ/km (9.14 MJ on the 6.439 km AI lap); qualifying at the net-zero rule's cap.
- Every Swofty op and override value is a string; every track value also goes in as a `db.set` (Dubai 114).
- **Inherited values:** every value the copy slot (`bahrain`) brings is set from Road America's own data or
  kept with a reason (the copy slot is Bahrain): weather (Wisconsin summer), crowd colours (USA), date, grid side, pit loss, trivia.
- The shipped collision stays at or under 1,000 cells (the game reads ~1,024; KMT H41).
- **Every lesson learned is documented** in `docs/LESSONS_RA.md`, in the same commit as its fix.
- Every shipped build: its sha256 recorded in the repo, and its base track file kept. Never delete the user's source
  files without asking. No model identifiers in commits.

- **The fleet playbook and gates (9 Dec 2026).** At the start of a session read `../Dubai-Autodrome/docs/PLAYBOOK.md` §0–§3 and §6 (§0: working on a budget; §7: the rulings where lessons conflict; §8.3: symptom → first suspect). Before every zip run `../Dubai-Autodrome/tools/gates/trackgates.py` with this track's config (`tools/gates/README.md` there; copy `configs/watkins_glen.json`). Both are on Dubai-Autodrome's branch `claude/epic-mccarthy-q4tedp` until merged.
