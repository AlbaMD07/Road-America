# Visual clean-up prompt (for Road America's next builds, and any community track)

Written after R10 (10 Dec 2026). Part A is the R10 visual audit as a repeatable method, with what it taught (RA lessons
36–43). Part B is Road America's open items from R10. Part C lists visual areas R10 never examined, to survey in
later builds. Paste the prompt below into a new session. Replace `<track>`, `<build>` and the paths for another track.

---

## The prompt

Visual audit and clean-up for `<track>`, build `<build>`, by the method of Road America R10 (`docs/VISUAL_CLEANUP_PROMPT.md`,
`builds/r10/NOTES.md`, `docs/LESSONS_RA.md` 36–43) and Watkins Glen 1.0.7 (`../Watkins-Glen/docs/LESSONS_WG.md` 37–45).
The usual rules apply:
- A private build; one build answers one question.
- Nothing drastic without asking me first: walls, collision, layout, stands, removals, landform.
- Never desaturate; OCD-architect neatness; no mesh simplification.
- Copy tools from the sibling repositories and never edit theirs.
- Every lesson goes in the lessons file, in the same commit as its fix.

### 1. Survey first, fix second
- Render the whole lap and pit lane before changing anything, from the same cameras every time
  (`tools/roadam/render/`: `export_ra.py`, `render_chunks.sh`, `pit_views.py`, `sheets.py`):
  - the lap every 60 m: forward, left and right;
  - the pit lane every 40 m, and pit-side views every 80 m;
  - the crowd views (`brender_crowd.py`, coloured by what each person stands on);
  - close views of every place a fault is suspected.
- Machine limits:
  - Render with `ulimit -v 9000000`, never alongside the build: the two together run out of memory.
  - Pit views go one per run.
- List every fault with its lap or pit distance and side (L/R) in `work/render_<build>/faults.md`. Then **measure each
  one** before fixing it: which surfaces are there, how high each is over the road and over his ground
  (`what_at`-style probes), and what material it is. A render shows a symptom; the measurement names the cause.
- After the fix, render the same views again and pair them (`render/compare.py before after out.jpg <views...>`). The
  verdict for each fault is one of: fixed, improved, unchanged, or worse. Report the ones still there plainly.

### 2. What to look for (each line names the earlier fix or lesson)
- **Grass and ground colour:**
  - EA's own grass (`core_grass_a_04` at EA's tint, broad map 0.25; RA 38, WG 38), never a lime or photo-derived tint.
  - One ground where one is meant: look for panels of two shades with straight edges, where two of his materials, or
    his and our filler band, meet.
- **Ground seams:**
  - Black lines, steps or holes where our ground edging meets his ground (`apron_meet`, RA 36, WG 39). Its name list
    must match the source's ground names: it matched nothing on R1–R9.
  - Also where our edging **lies over** his ground (s 3,840 L on R10): not handled yet.
- **Barriers:**
  - Rails stepping on slopes, offset joints and cut ends (`eabarriers.py`, RA 39, WG 40–42): each piece pitched to the
    ground, set-back walls overlapping 8 m at gaps, EA's end pieces.
- **Pit lane:**
  - The lane's surface smooth (`qa/pit_smooth_gate.py`, 6 cm).
  - Steps beside the lane and slashes at the entry and exit (RA 37, WG 37, 43).
  - A height fix goes in the **last stage that sets that height**, and is measured on the built package
    (RA 37: `pit_height.fix_off` changed nothing because `ground_ac` set it afterwards).
- **Crowd in unusual places** (`qa/crowd_audit.py`, `qa/crowd_ids.py`, RA 40):
  - Measure every person: the surface under the feet, the surface over the head, the distance to the road, the facing.
  - Then render the worst places.
  - Stands buried in his ground, crowd under paddocks, crowd on run-off or roofs.
  - Propose first if a fix removes many people or whole areas.
- **Stands:**
  - Backs seen from the lap (`qa/stand_back.py`, RA 43; lint sees only EA's grandstand models).
  - Stands seated on the ground, legs visible.

### 3. AI pace
Only if I ask. Otherwise leave it alone, and report the AI gates' numbers as they stand.

### 4. Ship gates
- Run every build gate, then Dubai's `tools/gates/trackgates.py` (the full command is in `builds/r10/NOTES.md`):
  - the lint input is the build-code package (`TRACK_JSON_AUDIT=…/build.json`);
  - the addon is the joined zip;
  - the manual gates are recorded with numbers in `builds/<build>/CHECKS.md`.
- A check that measured 0 is "not measured", not a pass (KMT H102). Give it its own measurement on the track's real
  objects (RA 43).
- dbcheck prints the code and its counts (RA 41).

### 5. Deliver
- Found and fixed, with before / after numbers and each render's verdict.
- Anything still there, with its lap distance and the measured cause.
- What to look at in game.
- The split zip, with the `copy /b` and `certutil` commands and the sha256.
- The build record: `NOTES.md`, `DELIVERY.json`, `CHECKS.md`, `GATES.md`, and the README row.
- Commit and push.

---

## B. Road America: open from R10 (start here next time)

| # | Item | Where | Measured | Proposed fix | Needs a yes? |
|---|---|---|---|---|---|
| 1 | Our ground edging lying **over** his grass, its edge a black line | s 3,840 L, 37–43 m off the road (find every other case first) | edging 2.2–4.2 m over his grass | `apron_meet` cover case: an edging triangle that is the top surface within BLEND_M of his ground, over it by more than UNDER_M, comes down to his height | yes (ground change) |
| 2 | Two-shade straight-edged grass panels | s 1,920–2,040 (faint), 3,000–3,060 R, 4,320–4,440 L, 5,220 L, 5,460 R | at s 3,060, his land1 and grassoutside differ 0.3–0.8 m in height | measure each panel's materials and normals; one material and smoothed normals across the join | propose with renders |
| 3 | Black jagged steps under the kerb; a thin seam | s 5,220 R, 5,400 R, 5,700 R | not yet | measure the kerb's outer edge against the ground beside it | — |
| 4 | Pit-entry slashes; pit-exit grey patches | pit s 325, 365, 445; 1,540 | not yet | measure where the lane, the road and the grass nose meet | — |
| 5 | Step along the pit lane's edge | pit s 360–500 | his landform 0.70–0.80 m under the lane | raise his ground near the lane in `ground_ac` (the last stage that sets it), visual and collision | yes (landform) |
| 6 | Crowd still flagged | plank row at the end of the big stand s 2,250–2,300 (57); s 3,250 (39 at −0.07 m); s 5,850 (6) | floating 337, sunk 649, inside 132 | seat each person by the bench under them, not by the stand's plane | propose if anyone is removed |
| 7 | Ground under the lowered bleachers draws black in the renderer | the 9 bleachers, s 2,442–5,862 | ground faces up; no shadow piece | check in game first; act only if it is dark there too | — |
| 8 | Stands with the lap behind them | 8 of 32: s 2,287, 2,332, 2,369, 3,235, 3,237, 3,269, 5,496 (infield, 102–151 m); s 2,640 (Carousel) | `qa/stand_back.py` | none unless you want stands moved | yes (stands) |
| 9 | AI: a corner zone with no brake line; EA braking 5.1 % (mark 5 %) | zone s 2,195–2,265 | `method_audit`; `brkcurve` | WG 26's keep_zones fix | yes (only on request) |

---

## C. Visual areas never examined yet (survey these in future builds)

Each line says what to look for and how to measure it, not only how to look at it.

**Track surface and markings**
- **Kerbs:** colour as vivid as the source (never desaturate), with clean ends.
  - No kerb drawn under grass or run-off (lint `visual.kerb_cover`: 89.4 m² on R10, never looked at).
  - Sausage kerbs seated on the road.
- **White lines and track limits:** continuous, even width, with no jog (lint `visual.line_jogs`: 1 m on R10, not
  located). Look at the pit lane's lines, box markings, the blend line, and the pit-exit line's end against the race
  line.
- **Asphalt:** patches of different tone where AC's and EA's surfaces meet; repeated tiling on long straights;
  rubbered racing line and skid marks (EA's tracks have both); grid slots and the start / finish line painted where
  the grid is.
- **Run-off:**
  - Paint pattern, gravel-trap outlines (neat curves, no ragged edges).
  - Gravel colour against EA's.
  - Tarmac run-off edges against the grass.

**Trackside objects**
- **Catch fences:** post spacing even, height consistent per section, tops level on slopes.
  - Moiré or alpha shimmer on the mesh at distance.
  - Fences crossing roads or gates.
- **Tyre walls:** stacks seated, colours, ends; the white tyre wall at s 1,320 L (a renderer artefact on R9: check it
  in game).
- **Signs and boards:**
  - Distance boards (150 / 100 / 50) placed at each braking point and on the correct side.
  - Marshal-post numbers in order.
  - No Bahrain or other-track sponsor left (pkg_audit covers names, not pictures: look at every advert texture).
  - Billboards facing the track, not their backs.
- **Floating or sunk objects:** for every placed object (signs, poles, light towers, huts, vehicles, tents, trees),
  measure the gap from its lowest point to the top ground under it, as `crowd_audit` does for people.
- **Objects through barriers or fences:** footprints that cross a wall or a fence line.
- **Trees:**
  - Trunks on the ground (Dubai seat_fix on R1, not rendered since).
  - None standing in run-off, on roads or in stands.
  - Tree cards don't flicker or pop at distance.
  - Tree lines neat along roads.
- **Bridges and the underpass:**
  - Bridge undersides and abutments meet the ground.
  - Nothing of a tunnel shell left on solid ground (WG 28).
  - No triangle spans the road.

**Buildings, pit and paddock**
- **Pit building and garages:** walls, roofs and doors seated; garage interiors lit; the pit wall gantries (the
  pit-wall stands, R9) aligned to the boxes.
- **Paddock:**
  - Motorhomes and tents in rows, aligned to the paddock roads.
  - The podium: its stage, backdrop and flag, with the US flag the right way round.
- **Texture resolution:** list every material whose texture is under 512 px over a large area, or blurry at the
  camera distance (the renderer's MAX_TEX hides this). Compare with EA's for the same kind of surface.
- **Missing normal / specular maps:** flat-looking roofs, walls and roads; a surface that is glossy or matte against
  EA's.

**Light, sky and world**
- **Shadows and lightmaps:**
  - Baked ambient occlusion where an object was moved or the ground lowered (e.g. the bleachers): look for dark ghosts.
  - Shadow acne and contact shadows under stands.
- **Coplanar surfaces (z-fighting):** two surfaces within 2 cm of each other over the same area flicker in game.
  Measure the pairs (decals over ground, his and our ground at the same height, paint over asphalt).
- **The world's edge:** the end of his terrain, the horizon line, and the skybox seam from high cameras (TV,
  helicopter). No view should see past the land's edge into empty space.
- **Time of day and weather:** a dusk and an overcast render. In game, rain puddles and wet-road reflections against
  EA's, and the rain blockers in the garages (R8).

**Cameras and the player's views**
- **TV and replay cameras:** each camera's view must not start inside a fence, a tree or the ground. Each camera
  should follow its section; transitions without a jump.
- **Onboard look at the braking points:** the view the player brakes from (s −150 to 0 at each corner): boards,
  kerbs and markers readable.
- **Minimap and menu art:** the minimap matches the lap; the menu pictures are Road America's (G25 relies on R1's look).

**Crowd and life**
- **Crowd density and colours:** stands neither empty nor packed against EA's density; US crowd colours (R7); no
  crowd colour clash.
- **Marshals, pit crew and vehicles:** marshals at every post, facing the track; recovery vehicles parked straight,
  off the run-off.

---

## How to use this file
- Each build answers one question: pick one row from B, or one area from C, per build. Survey it with renders and
  measurements, propose, wait for a yes where the row says so, fix, then re-render the same views.
- Move an item from C to B once it has been surveyed and measured, and from B to the lessons file once it is fixed.
