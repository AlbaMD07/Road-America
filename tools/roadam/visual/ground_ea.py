"""One ground in EA's own textures (R5; the user, 7 Dec 2026: "replace any land textures that are not of the standards of
EA with EA's own textures"; lesson 29).  Materials only: no mesh, collision or physics change.

What was under the cars' surroundings (measured from R4's package, docs/reviews/RA_VISUAL_AUDIT.md):
- LilSki's ground (ac_land_grassinside / grassoutside / grasstall / grasstallout, 131 ha) is a satellite photo: one
  4,096 px image per side stretched over ~1.2 km (0.27 m a texel, no tiling), with the woods, buildings, roads and
  parked cars of the real site baked into it, on a flat normal map (ac_neutral_n): EA's trees stand on photo trees,
  and the ground has no surface detail.
- His verge strips beside the road (ac_land_land1, 20 ha) are a grey 1,024 x 4,096 strip map (mean 173/165/163,
  saturation 0.06): in AC a mask for his multi-layer shader, drawn by our import as plain grey bands.
- His access roads, car parks and camp roads (ac_land_ltroad, 21 ha): AC asphalt on the flat normal map.
- Our apron (kwt_outfield_sand_01, 567 ha) and grass band (kwt_infield_grass_01) are EA's grass, but their macro map
  (weight 0.5-0.85) is Bahrain's aerial photo (bah_terrain_a_01_m): Bahrain's roads, car parks, runway and track
  outline shade the ground of Road America at random.  The gravel shares it.
- The ground beyond the 2 km grid (kwt_terrain_a_02, out to 9 km) is Bahrain's desert aerial map, tinted sand.

What it becomes (EA's way, Dubai G20 / lesson 77, Aragón 0.38 "one ground"):
- his ground and verge strips: EA's grass (core_grass_a_02, its albedo, normal and surface maps), world-mapped at the
  apron's own repeat (0.032 x 2.001 per m: 15.6 m), so his ground and ours are one material and one pattern;
- his access roads: EA's paddock tarmac, the same material as our paddock (bah_asphalt_a_01, world-mapped);
- every EA terrain material: EA's neutral macro (blank_macro_a_01_m, flat 128) instead of Bahrain's photo;
- the outer ground: EA's grass, world-mapped;
- one grass colour everywhere: GRASS_TINT, greener than his photo's lawns (EA's grass averages 87/81/46, olive; his
  lawns 118/127/75, saturation 0.40): x GRASS_TINT it averages 100/122/50, saturation 0.59 (never less vivid).
His photo maps and Bahrain's two photos are then referenced by nothing and leave the archive.

    python ground_ea.py <package dir> <out package dir> [archive name, default roadame.erp]"""
import json, shutil, sys
from pathlib import Path

# R10 (lesson 38; Watkins Glen lesson 38, the user on WG 1.0.5: "way too green ... use the grass textures of other stock
# tracks that fit"): EA's core_grass_a_04 at EA's own grass tint (Bahrain's grass layers), not core_grass_a_02 boosted
# to a lime green (R5's GRASS_TINT 1.33 / 2.34 / 1.15: 100/122/50, against EA's 67/71/32 olive)
GRASS = "eaid://environment_package/core_assets/shared_textures/terrain/biomes/core_grass_a_01/core_grass_a_04_{}.tif"
BLANK_MACRO = "eaid://environment_package/core_assets/shared_textures/default/textures/blank_macro_a_01_m.tif"
GRASS_TINT = (0.595, 0.708, 0.571)     # EA's grass tint (Bahrain's bah_infield/outfield_grass layers 2, 4)
BROAD = {"me_broadMapColourIntensity": 0.25, "me_broadMapNormalIntensity": 1.0}   # as bah_offtrack_beige_a_01 (WG 38)
WSM = 0.032 * 2.001                     # the apron's layers: wsm_scale x uscale (1 / 15.6 m)
HIS_GRASS = ("ac_land_grassinside", "ac_land_grassoutside", "ac_land_grasstall", "ac_land_grasstallout", "ac_land_land1")
HIS_ROAD, PADDOCK = "ac_land_ltroad", "kwt_paddock_tarmac_a_01"
EA_GRASS_TERRAIN = ("kwt_outfield_sand_01", "kwt_infield_grass_01")
EA_TERRAIN = EA_GRASS_TERRAIN + ("kwt_gravel_a_01",)
OUTER = "kwt_terrain_a_02"
FREED = ("land_landinside_dh", "land_landoutside_dh", "land_landstrip_dif_dh", "land_asphalt_clean_dh",
         "bah_terrain_a_02", "bah_terrain_a_01_m")


def short(name: str) -> str:
    b = name.split("?")[0].rsplit("/", 1)[-1]
    for ext in (".image", ".tif", ".material"):
        b = b[:-len(ext)] if b.endswith(ext) else b
    return b


def main(pkg, out, archive="roadame.erp"):
    from egoformats.erp import Erp, Resource
    from egoformats.material import Material
    pkg, out = Path(pkg), Path(out)
    e = Erp.read(pkg / archive)
    res = list(e.resources)
    mats = {short(r.name): i for i, r in enumerate(res) if r.type == "GfxMaterialRes"}
    need = set(HIS_GRASS) | {HIS_ROAD, PADDOCK, OUTER} | set(EA_TERRAIN)
    missing = sorted(need - set(mats))
    assert not missing, f"materials not in the archive: {missing}"
    rep = {"grass_tint": GRASS_TINT, "repeat_m": round(1 / WSM, 2), "materials": {}}

    def put(s, m):
        r = res[mats[s]]
        res[mats[s]] = Resource.like(r.name, r, [m.to_bytes()] + [f.data() for f in r.fragments[1:]])

    def parse(s):
        return Material.parse(res[mats[s]].fragments[0].data())

    for s in HIS_GRASS:
        m = parse(s)
        assert "lt_ribbon" in m.shader, (s, m.shader)
        was = m.textures.get("me_baseAlbedoMap")
        m.set_texture("me_baseAlbedoMap", GRASS.format("dh"))
        m.set_texture("me_baseNormalMap", GRASS.format("n"))
        m.set_texture("me_baseSurfaceMap", GRASS.format("s"))
        m.set("me_baseMapWSM", 1)
        m.set("me_baseMapUScale", WSM); m.set("me_baseMapVScale", WSM)
        m.set("me_baseMapUOffset", 0.0); m.set("me_baseMapVOffset", 0.0)
        m.set("me_baseMapTint", GRASS_TINT)
        for k, v in BROAD.items():
            m.set(k, v)
        put(s, m)
        rep["materials"][s] = {"was": short(was), "now": "core_grass_a_04 (world-mapped, EA's grass tint, broad map)"}

    road = res[mats[HIS_ROAD]]                  # the paddock's own material, under his road's name
    pad = res[mats[PADDOCK]]
    res[mats[HIS_ROAD]] = Resource.like(road.name, road, [f.data() for f in pad.fragments])
    rep["materials"][HIS_ROAD] = {"was": "land_asphalt_clean", "now": f"{PADDOCK} (EA's paddock tarmac)"}

    for s in EA_TERRAIN:
        m = parse(s)
        assert "terrain_4way" in m.shader, (s, m.shader)
        was = m.textures.get("me_macroMap")
        m.set_texture("me_macroMap", BLANK_MACRO)
        if s in EA_GRASS_TERRAIN:
            for k in (1, 2, 3, 4):
                m.set_texture(f"me_layer{k}_albedoMap", GRASS.format("dh"))
                m.set_texture(f"me_layer{k}_normalMap", GRASS.format("n"))
                m.set_texture(f"me_layer{k}_surfaceMap", GRASS.format("s"))
                m.set(f"me_layer{k}_tint", GRASS_TINT)
        put(s, m)
        rep["materials"][s] = {"macro_was": short(was), "macro_now": "blank_macro_a_01_m",
                               "tint": GRASS_TINT if s in EA_GRASS_TERRAIN else "kept"}

    m = parse(OUTER)
    assert "terrain_single" in m.shader, m.shader
    was = m.textures.get("me_diffuseMap")
    m.set_texture("me_diffuseMap", GRASS.format("dh"))
    m.set_texture("me_normalMap", GRASS.format("n"))
    m.set_texture("me_surfaceMap", GRASS.format("s"))
    for kind in ("diffuse", "normal", "surface"):
        m.set(f"me_{kind}WSM", 1)
        m.set(f"me_{kind}WSMScale", WSM)
    m.set("me_diffuseTint", GRASS_TINT)
    put(OUTER, m)
    rep["materials"][OUTER] = {"was": short(was), "now": "core_grass_a_04 (world-mapped, EA's grass tint)"}

    # EA's packages carry their own copies of the core textures their materials name (WG lesson 34): bring
    # core_grass_a_04's from Bahrain's archives
    from kuwaitpkg.stockbundle import bundle
    changed = set(HIS_GRASS) | set(EA_GRASS_TERRAIN) | {OUTER}
    res, rep["bundle"] = bundle(res, [r for r in res if r.type == "GfxMaterialRes" and short(r.name) in changed])

    # textures nothing references any more leave the archive (only the ones this step freed)
    refs = set()
    for r in res:
        if r.type == "GfxMaterialRes":
            refs |= {short(t) for t in Material.parse(r.fragments[0].data()).textures.values()}
    dropped = []
    keep = []
    for r in res:
        s = short(r.name)
        if s in FREED and s not in refs and r.type != "GfxMaterialRes":
            dropped.append(r.name.rsplit("/", 1)[-1])
            continue
        keep.append(r)
    for s in FREED:
        assert s not in refs, f"{s} is still referenced"
    rep["textures_dropped"] = sorted(dropped)
    for s in (GRASS.format("dh"), GRASS.format("n"), GRASS.format("s"), BLANK_MACRO):
        assert any(r.name.split("?")[0] == s for r in keep), f"{s} not in the archive"

    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(pkg, out, ignore=shutil.ignore_patterns(archive))
    o = Erp(e.version)
    o.resources = keep
    o.write(out / archive)
    rep["resources"] = [len(res), len(keep)]
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
