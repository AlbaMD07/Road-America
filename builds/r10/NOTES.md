# R10 / Swofty 1.9.0: the visual audit, the way Watkins Glen 1.0.7 was done (10 Dec 2026)

**The question:** does Road America look as neat as a stock track: EA's grass, no seams or black steps in the ground,
barriers that follow the ground, every spectator on a seat or on the ground? From a render survey of the whole lap and
pit lane (R9, before) and the same views again (R10, after). Private build.

| File | Bytes | sha256 |
|---|---|---|
| `Road America - 1.9.0_PRIVATE.swoftyaddon` (joined) | 459,410,696 | `c717c61b76a1c58bbbd89c05b1b18d2dd103753e6fbaa6051c74de8ff8e9b423` |
| `.part0` | 419,430,400 | `af874e1b740de6b4e81219cd9d85b1567d44475c56fae465925f59a2c193c3a1` |
| `.part1` | 39,980,296 | `8cf2e7e6a7aba86fb6e4c3f678ac262f02a5ba69770294227077e257f69b4269` |

    copy /b "Road America - 1.9.0_PRIVATE.swoftyaddon.part0" + "Road America - 1.9.0_PRIVATE.swoftyaddon.part1" "Road America - 1.9.0_PRIVATE.swoftyaddon"
    certutil -hashfile "Road America - 1.9.0_PRIVATE.swoftyaddon" SHA256

Remove R9 (1.8.0) from Swofty first (same code `road_america`).

## Found and fixed (lessons 36-43)

| Fault (R9 survey) | Fix | Before (R9) | After (R10) |
|---|---|---|---|
| Lime grass (core_grass_a_02 x a lime tint) | EA's `core_grass_a_04` at EA's tint (0.595, 0.708, 0.571), broad map 0.25 (RA 38, WG 38) | sRGB 100/122/50, sat. 0.59 | EA's olive, 67/71/32, sat. 0.54 |
| Ground seams, black steps, straight-edged lighter panels, our apron poking through his grass | `apron_meet.py` with LilSki's ground names (RA 36): the apron re-cut to meet his ground | no join (R1-R9) | 71,901 triangles re-cut |
| Rails stair-stepping on the hills, offset joints at marshal gaps, cut ends | `eabarriers.py` from WG (RA 39): pieces pitched to the ground, set-back walls overlap 8 m, EA's end pieces | stepped | 6 set-back gate walls; end pieces 56 + 56 + 38 + 38 |
| 9 small bleachers buried in his ground (people on bare grass) | his ground lowered to each stand's legs, ramped back over 8 m (`bleacher_ground.py`; your yes, 10 Dec) | 485 of 829 on a seat; ground 1.15-1.83 m over the feet | 829 of 829 on a seat (gap p5/50/95 -0.11/-0.04/+0.03 m) |
| Podium crowd under the paddock | each member on the ground under it (`crowd_ground.py`) | 624 people 1.1-3.9 m under the ground | 624 on the ground (gap 0), none inside anything |
| Whole crowd (15,251 people, `crowd_audit.py`) | the two fixes above | floating 959, sunk 902, inside something 711, on his bare ground 463, gap p99 5.14 m | floating 337, sunk 649, inside 132, on his ground 304, gap p99 0.38 m |
| Camtrack tile 0 at (0, 4), not EA's (0, 0) (crashed WG W2; trackgates G3) | an empty (0, 0) tile written first (RA 42) | 63 tiles, tile 0 at (0, 4) (R1-R9) | 64 tiles, tile 0 at (0, 0) |
| dbcheck / opcheck could pass on nothing (WG 45) | print the code and counts, fail on 0 (RA 41) | | `road_america`: 100 track overrides + 519 overrides, 0 problems; 292 / 292 db.sets |

## Gates

- Build: lint 15 pass / 5 warn / 0 fail (R9 14 / 6 / 0): cells 987, 0 holes + 4 hairlines, 220 steps (0 over 0.25 m
  off the pit lane), kerb cover 89.4 m2, line jogs 1 m. Pace 83.99 / 98.89 s (-0.01 %), spike 13.2 km/h, fom_car PASS
  (2026 and 2025 packages), pkg_audit PASS, origin -5 m, pit_smooth 0.045 m over 33,060 / 33,060 points, trackinfo
  64 tiles with tile 0 at (0, 0).
- Ship: swofty.json shape PASS; dbcheck `road_america` 100 + 519, 0 problems; opcheck 292 / 292 / 292.
- Dubai's `trackgates.py` (`work/gates/r10/GATES.md`): 15 PASS, 13 MANUAL (records in `CHECKS.md`), 1 FAIL: G6,
  lint's `scene.stand_back` measured 0 of 0 (it sees only EA grandstand models); measured instead on LilSki's
  stands: 32, 8 WARN (RA 43). The manual records say G12 (braking 5.1 %, mark 5 %, as R9) and G13 (one corner zone
  without a brake line, s 2,195-2,265) are over the mark; both are AI, left alone in this build.

## Renders (before R9 / after R10, the same views)

Same cameras, R9's package against R10's (`tools/roadam/render/compare.py`; sheets in `work/render_r10/cmp/`): 321 lap
views, 83 pit views, 13 crowd views, 4 close views.

**Fixed (the fault gone in the after view):**
- Grass: EA's olive everywhere; no lime.
- Rails on the hills: one continuous line following the ground at s 2,400-2,520 L, 4,380 L, 5,220 L, 5,400 R,
  6,060-6,120 R (stepped before). Marshal gaps at s 4,200 L and 5,460 R: the set-back rail overlaps behind a fence
  gate, cut ends capped with EA's end pieces.
- The black hole by the A board at s 5,580 L; the two black seams at s 6,060 L (faint now); the black jagged seams
  across the fields at s ~3,200 and the paddock field (mostly gone); the black steps in the fields behind the pit lane
  (pit 340, 420); the grey slabs over the hill behind the pit exit (pit 1,620); the seam at pit entry 405.
- The light straight-edged grass panels at s 1,920-2,040 R: mostly gone (faint facets left).
- The 9 small bleachers: stands visible on their legs, people on the seats (were on bare grass with no stand);
  the podium crowd stands on the paddock (was under it).

**Still there (not fixed by R10):**
- s 3,840 L: a sunken rectangle with a black far edge. Measured: our apron (kwt_outfield_sand) lies over his grass
  37-43 m off the road and stands 2.2-4.2 m above it; its edge is the black line. apron_meet blends the apron where
  it meets his ground side by side, not where it covers it.
- Straight-edged grass panels of two shades beside the road at s 3,000-3,060 R, 4,320-4,440 L, 5,220 L, 5,460 R
  (now darker, not lighter: where two of his grass materials, or his and our filler band, meet; at s 3,060 his land1
  and grassoutside differ by 0.3-0.8 m in height).
- Black jagged steps under the kerb at s 5,220 R and 5,400 R; a thin seam at s 5,700 R.
- Pit entry (pit s 325, 365, 445): black slashes where the lane, the road and the grass nose meet.
- Pit 420 b: the step along the lane's edge (his landform, 0.70-0.80 m at pit s 360-500; lesson 37).
- Pit 1,540: grey patches interleaved with the grass beside the exit.
- The renderer draws the ground under each lowered bleacher black (shade under a low, solid deck; the ground there
  faces up, none of its 2,157 triangles reversed, and the bleacher has no shadow quad). To look at in game.

## Left (your call or a later build)

1. s 3,840 L (and wherever our apron lies over his ground): bring the apron down to his ground where it covers it
   (apron_meet's cover case). A ground change; R11 if you want it.
2. The two-shade grass panels and the kerb-edge steps (s 3,000-5,700): a further ground pass, proposed with renders.
3. The pit-side landform step (0.70-0.80 m at pit s 360-500): raising his ground there changes his landform beside
   the pit entry: your call.
4. Pit entry slashes and the pit-exit grey patches (pit s 325-445, 1,540).
5. Crowd still flagged (`crowd_audit`): floating 337, sunk 649, inside 132 (mostly bench planks of the big stands);
   102 seat-crowd people on his ground (57 at s 2,250-2,300, the plank row at the end of the big stand; 39 at s 3,250
   at -0.07 m; 6 at s 5,850).
6. AI (left alone in this build, as you asked): one corner zone without a brake line (s 2,195-2,265; WG 26) and EA's
   braking 5.1 % against a 5 % mark (as R9). Both move the AI; say if you want them.
7. Stands with the lap behind them (RA 43): 8 of 32, seven across the infield at 102-151 m, one at s 2,640 by the
   Carousel. Moving stands is your call.

**To check in game:** the grass colour; the rails on the hills (s 2,400-2,520, 6,060); the 9 bleachers (s 2,442-5,862)
on their legs, and the ground under them; the podium crowd after a race; the track loads (the camtrack track info
changed: tile 0 now at (0, 0)).
