# Road America: visual audit against the OCD rules (7 Dec 2026, after R4)

The user (7 Dec): "go over the lessons learned regarding visuals in the Motorland and Dubai repos; specifically about my
OCD about symmetry, visual appeal, every element installed on the track serving a purpose and audit the Road America
track and tell me what you would do differently. Also, replace any land textures that are not of the standards of EA
with EA's own textures."

No renders here (no Blender in this environment): everything below is measured from R4's package and LilSki's files
(texture decodes, texel density from the UVs, plan views, seating against the ground).

## 1. The rules, from the siblings' lessons

| Rule | Where it was learned |
|---|---|
| One ground, on EA's material; never a patchwork of grounds | Aragón 29, 35, 0.38 (Kyalami: "clean looking, no random shapes"); Dubai 71, 77 |
| EA's assets are the material, the source only says where | Dubai report 3.3; Aragón 31 (EA barriers, EA trees) |
| Colours as vivid as the source or more; grass tinted greener, never duller | Dubai 77; CLAUDE.md |
| Placed things in rows on a line the circuit already has, one model per line; random reads as random | Dubai 77, 80, 83, 84, 103 |
| Every object near the track has a job; remove what has none | Dubai 111 (373 of 413 AC vehicles out) |
| Nothing floats; nothing left over from the source | Dubai 78; seat_fix (71) |
| Neat outlines, run-off by the circuit's own shape, barriers as offsets of the track | Dubai 72, 81, 98, 101, 110 |
| Find whose geometry a shape is before fixing it | Dubai 71, 82 |

## 2. What was found

### 2.1 The ground: not EA's, and a patchwork (fixed in R5)

| Ground | Area | What it was | Against EA |
|---|---|---|---|
| LilSki's grass (`ac_land_grassinside`, `grassoutside`, `grasstall`, `grasstallout`) | 131 ha | **A satellite photo**: one 4,096 px image per side stretched over ~1.2 km (0.27 m a texel, no tiling), on a flat normal map. The real site's woods, buildings, roads and parked cars are printed into it. | EA's terrain is a tiling grass detail (15.6 m repeat) with its own normal and surface maps. Here EA's trees stood on photo trees, and the ground had no surface detail. |
| His verge strips (`ac_land_land1`) | 20 ha | A grey strip map (mean 173/165/163, saturation 0.06): in AC, a mask for his multi-layer shader. Our import drew it as **plain grey bands along the track**. | Wrong material. |
| His access roads, car parks, kart track (`ac_land_ltroad`) | 21 ha | AC asphalt on a flat normal map | Our paddock is EA's tarmac: two asphalts. |
| Our apron and grass band (`kwt_outfield_sand_01`, `kwt_infield_grass_01`) | 569 ha | EA's grass, but its macro map (weight 0.5-0.85) is **Bahrain's aerial photo** (`bah_terrain_a_01_m`) | Bahrain's roads, car parks, runway and track outline shaded the ground here at random. The gravel shared it. |
| Beyond the 2 km grid (`kwt_terrain_a_02`) | out to 9 km | **Bahrain's desert aerial map**, tinted sand (0.72/0.61/0.45) | A beige desert horizon around a Wisconsin circuit. |

R5 (`tools/roadam/visual/ground_ea.py`, materials only, lesson 29):
- All of his ground, verges included, is EA's grass (`core_grass_a_02`: albedo, normal and surface maps). It is world-mapped at the apron's own repeat, so his ground and ours are one material and one pattern.
- His roads take EA's paddock tarmac, the same material as our paddock.
- Every EA terrain material takes EA's neutral macro.
- The horizon is EA's grass.
- There is one grass colour everywhere: EA's grass averages 87/81/46 (olive), his lawns 118/127/75 (saturation 0.40). With the tint (1.33, 2.34, 1.15) EA's grass averages 100/122/50, saturation 0.59: greener and more vivid than his.
- His three photo maps, his strip and asphalt maps and Bahrain's two photos (17 MB) leave the archive.

### 2.2 Objects: each has a job

Plan view of LilSki's placed objects (`ac_veh_*`, tents, toilets, light towers):
- **RVs, tents, trucks and parked cars**: 470 cars, ~3,000 vehicle and ~5,000 tent pieces. They stand in **rows along his campground and paddock roads**, 50-150 m from the track. That is Road America's own campground: a job, in rows, on lines the circuit has. Keep.
- **Portable toilets**: about 20 small clusters at spectator areas. Keep.
- **Portable light towers** (`ac_generators_portablelight`, about 20 places): single units dotted around the outfield, not in rows and mostly not by the paddock. This is the one set that fails "a job and a line" (Dubai 111). **Proposed: remove those outside the paddock and campground** (asks first: a removal).
- **The kart track's tyre wall** (698 small pieces) belongs to his infield kart track. Keep.
- **Rocks** (4 boulders by the infield road, his texture on a flat normal map). Minor: either EA's rock material or out. Proposed, not done.

**Seating**, as the lowest point per 8 m patch against the ground under it:
- Medians are within ±0.2 m for every set.
- But 9-12% of the vehicle and tent patches, and about 27% of the toilet and light-tower patches, have their lowest point more than 0.5 m above the ground.
- These are candidates for floating. The measure is coarse (a slope or a bank under a patch reads the same), so **in-game screenshots of any floating object would settle it**. If confirmed, the fix is a per-object drop in the import, as Dubai's seat_fix does for placed objects.

### 2.3 Trees, barriers, run-off

- **Trees**: EA's broadleaf stand at LilSki's tree places (27,448). They are woods, not plantings, so "rows" does not apply. Woods read as woods. Since R5, none stands on a photo tree.
- **Barriers**: EA's pieces on every collision wall (Aragón 31). The barrier lines are the collision's, which follow LilSki's walls.
- **Run-off**: drawn in LilSki's own shapes from his physics (`runoff_ra.py`), so the outlines are his. Not re-measured here. The R1 plan views showed no ragged ends.

## 3. What I would do differently (ranked)

1. **The ground first, day 1** (done now in R5): decode every source ground texture before the first build. A photo-bake ground, a mask drawn as albedo or a donor's aerial macro are each visible as soon as decoded, and none needs a render. → Carry-over check: `ground_ea.py`'s list against `terrain_report.json` on every new track.
2. **Never inherit a donor's macro or horizon map.** Bahrain's aerial photo went under every terrain material we drew, and Bahrain's desert became the horizon. KMT's terraingen copies them by default. On any non-Bahrain track they are wrong.
3. **The light towers** (2.2): ask, then remove the ones without a job.
4. **Seating of his campground objects** (2.2): confirm in game, then drop per object.
5. **His buildings and stands still wear his textures on flat normal maps** (every `ac_objects_*` material). They are not land, so they are out of this request. EA's own materials on his buildings would be a large job, one material at a time, starting with the biggest surfaces (bleachers 107k triangles).

## 4. Steps 3-5, settled with Blender renders (7 Dec, after R5; `tools/roadam/render/`)

- **Light towers (step 3): kept.** The 27 units (6 m trailers, 2.5 m tall) stand at corner-worker posts (each with a tent and a
  toilet) and on paddock tarmac; one stands alone on grass. They have a job: no removal.
- **Floating (step 4): none found.** Close renders of trailers and toilets show their shadows meeting the ground. The 8 m
  patch measure (2.2) read slopes and banks as gaps: it is not a floating test.
- **The black curves in the aerial renders** are his kart track's and access roads' asphalt seen edge-on (R4 shows the
  same); top-down they are roads, not holes.
- **His buildings and stands (step 5): kept as they are.** At race distance they read clean and coloured (the Elkhart Lake
  party deck's own signage, white tents, grey sheds); EA's materials would cost his circuit's identity for a normal map
  nobody sees from the track.
