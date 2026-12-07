# Renders of a Road America package (KMT's kmtrender, unedited, driven from here)

Blender 4.0 from apt (`apt-get install blender python3-numpy python3-pil`); `kmtrender` imports `bpy`, so its renderer
runs inside Blender's Python (`brender.py`).  `export_ra.py` wraps `kmtrender export`:
- world-space mapping as the game draws it (lt_ribbon `me_baseMapWSM`, terrain_4way layer wsm, terrain_single
  `me_diffuseWSM`); kmtrender alone draws every surface in its mesh UVs;
- trees thinned (`THIN`, every n-th) and one garage set (the other five game modes' are copies) so it fits 15 GB;
- kmtrender reads `kuwaitc.erp`: give it a folder with `kuwaitc.erp` linked to `roadame.erp`.

    ln -s <pkg>/roadame.erp scene_pkg/kuwaitc.erp
    THIN=12 MAX_TEX=512 python export_ra.py scene_pkg scene          # from vendor/kuwait-f1-mod/tools/render
    blender -b --python brender.py -- scene views.json out 16       # one view per run: ~5 GB, ~1.5 min at 960x540

Views: `[{"name", "eye", "at", "lens", "radius"}]` in the game frame; radius 400 m for cockpit views, 650 m aerial.
The renders are of LilSki's art and EA's: private, never committed.
