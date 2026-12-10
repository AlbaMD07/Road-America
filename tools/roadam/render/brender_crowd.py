"""brender.py with the crowd drawn (R10 crowd audit): kmtrender draws no crowd members, so each member of a crowd audit
(qa/crowd_audit.py rows: hip-height positions) is drawn as a 0.45 m x 1.75 m post from its feet (hip - 0.92 m), with
a short arm towards where it faces: magenta on a seat, red elsewhere.
    blender -b --python brender_crowd.py -- <scene> <views.json> <out dir> <samples> <crowd_audit.json>"""
import sys, json, math
from pathlib import Path
sys.path.insert(0, "/home/user/Road-America/vendor/kuwait-f1-mod/tools/render")
argv = sys.argv[sys.argv.index("--") + 1:]
from kmtrender import blend
import numpy as np
scene, views, out, samples, audit = argv[0], argv[1], argv[2], int(argv[3]), argv[4]
rows = json.load(open(audit))["rows"]
_build = blend.build


def build(bpy, scene_dir, centre=None, radius=None):
    st = _build(bpy, scene_dir, centre, radius)
    import bmesh
    for ok, col in ((True, (1.0, 0.0, 1.0, 1)), (False, (1.0, 0.05, 0.0, 1))):
        bm = bmesh.new()
        n = 0
        for r in rows:
            p = np.array(r["xyz"])
            if centre is not None and (abs(p[0] - centre[0]) > radius or abs(p[2] - centre[1]) > radius):
                continue
            if (r["below_kind"] == "seat") != ok:
                continue
            f = p[1] - 0.92
            m = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.22, radius2=0.22, depth=1.75)
            for v in m["verts"]:
                v.co.z += 0.875
                v.co.x += p[0]; v.co.y += -p[2]; v.co.z += f
            n += 1
        me = bpy.data.meshes.new(f"crowd_{ok}")
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(f"crowd_{ok}", me)
        bpy.context.scene.collection.objects.link(ob)
        mat = bpy.data.materials.new(f"crowd_{ok}")
        mat.use_nodes = True
        b = mat.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = col
        ob.data.materials.append(mat)
        print("crowd posts", ok, n, flush=True)
    return st


blend.build = build
paths = blend.render(Path(scene), json.load(open(views)), Path(out), samples=samples, size=(960, 540))
print("RENDERED", len(paths))
