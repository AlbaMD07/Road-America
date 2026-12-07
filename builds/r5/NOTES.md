# R5 / Swofty 1.4.0: one ground in EA's textures (7 Dec 2026)

**The question:** does the ground read as EA's? The user (7 Dec): "replace any land textures that are not of the
standards of EA with EA's own textures". The audit and findings are in `docs/reviews/RA_VISUAL_AUDIT.md` (lesson 29).
Everything else is R4's (`builds/r4/NOTES.md`). Private build, for the user's own use.

## 1. The files

| File | Bytes | sha256 |
|---|---|---|
| `Road America - 1.4.0_PRIVATE.swoftyaddon` (joined) | 451,543,931 | `e379ed1c59e43f8a6c182e24093dedd260fe2fcffc2b6bbc573c156f52c3c78e` |
| `.part0` | 419,430,400 | `8f365ddb042874cd4991f667a59ffa4c3dcd32f647927b32c4e924fe3c20a605` |
| `.part1` | 32,113,531 | `8bce4eb94b1dbeccedf35f66c2c7bea2b9de231dab05c5d98ef318564007aa69` |
| `road_america.erp` inside | 451,483,081 | `2f580564269df7d58ebd008ce262495508a16c2bc4a7f7758687d10c22e94d5f` |

## 2. Join and check (Windows)

    copy /b "Road America - 1.4.0_PRIVATE.swoftyaddon.part0" + "Road America - 1.4.0_PRIVATE.swoftyaddon.part1" "Road America - 1.4.0_PRIVATE.swoftyaddon"
    certutil -hashfile "Road America - 1.4.0_PRIVATE.swoftyaddon" SHA256

The hash must read `e379ed1c…c78e`. Remove R4 (1.3.0) from Swofty first: they share the code `road_america`.

## 3. What changed from R4 (materials only: `tools/roadam/visual/ground_ea.py`)

| Material | R4 | R5 |
|---|---|---|
| LilSki's grass (4 materials, 131 ha) | satellite photo, flat normals | EA `core_grass_a_02`, world-mapped 15.6 m |
| His verge strips (20 ha) | grey mask drawn as grey bands | EA grass |
| His access roads, car parks, kart track (21 ha) | AC asphalt | EA paddock tarmac (our paddock's material) |
| Our apron, grass band, gravel | EA's, shaded by Bahrain's aerial photo (macro) | EA's neutral macro |
| Horizon beyond 2 km | Bahrain's desert map | EA grass |
| Grass colour | three different | one: tint (1.33, 2.34, 1.15), 100/122/50 average |

17 MB of photo textures left the archive (4,032 -> 4,020 resources). No mesh, collision, AI, manifest or physics
change.

## 4. Gates (all passed)

Lint 14 pass, 6 warn, 0 fail (as R4). Pace 83.99 / 98.89 s (-0.00%), spike 13.2 km/h, fom_car within limits, pkg_audit,
origin -5 m, ship-code rename 597 resources.

## 5. Renders (Blender, first time on this track; `tools/roadam/render/`)

R4 against R5 from 8 cockpit and 3 aerial views: R4's grey verge bands along most of the lap and the photo patchwork
(a white unpainted patch of his photo by the Carousel and the straight) are gone; R5's ground is one grass. The
renderer draws colour maps only (not the game's shaders or exposure): the in-game look is the verdict.

## 6. To test in game

Look at the verges, the infield and the horizon. Is the grass colour right (too dark, too yellow, too green)? The tint
is one number to change.
