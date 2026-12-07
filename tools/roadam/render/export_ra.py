"""kmtrender export for Road America (scratch driver; KMT's tool unedited):
- world-space mapping (WSM) as the game does it: lt_ribbon me_baseMapWSM, terrain_4way layer1 wsm, terrain_single diffuseWSM
- trees thinned (THIN: keep every n-th) so the export fits in memory"""
import os, sys, json, struct
import numpy as np
from pathlib import Path
import kmtrender.scene as S
from egoformats.material import Material

THIN = int(os.environ.get("THIN", "1"))
SKIP_TREES = os.environ.get("SKIP_TREES", "0") == "1"

def wsm_scale(by, name):
    r = by.get(name)
    if r is None: return None
    try: m = Material.parse(r.fragments[0].data())
    except Exception: return None
    g = lambda k: (lambda v: float(v[0] if isinstance(v, tuple) else v))(m.get(k))
    try:
        if "lt_ribbon" in m.shader and int(g("me_baseMapWSM")) == 1: return (g("me_baseMapUScale"), g("me_baseMapVScale"))
    except Exception: pass
    try:
        if "terrain_4way" in m.shader and int(g("me_layer1_wsm")) == 1:
            return (g("me_layer1_wsm_scale") * g("me_layer1_uscale"), g("me_layer1_wsm_scale") * g("me_layer1_vscale"))
    except Exception: pass
    try:
        if "terrain_single" in m.shader and int(g("me_diffuseWSM")) == 1: return (g("me_diffuseWSMScale"),) * 2
    except Exception: pass
    return None

def export_terrain(erp, by, tex, B, rep):
    sys.path.insert(0, str(Path(S.__file__).resolve().parents[2] / "terraingen"))
    from terraingen.verify import mesh_from_erp
    for r in erp.resources:
        if not r.name.endswith("terrain.idf?context=render"): continue
        m = mesh_from_erp(erp, r.name.split(".idf")[0])
        for k, name in enumerate(m.res.materials):
            if not m.res.material_streams[k]: continue
            F = m.material_triangles(k)
            if not len(F): continue
            g = m.stream_group(k)
            info = S.material_info(by, name, tex)
            if info["skip"]: continue
            P = g["position"][:, :3][F].astype(np.float32)
            N = g["normal"][:, :3][F] if "normal" in g else None
            ws = wsm_scale(by, name)
            if ws is not None:
                uv = P[..., [0, 2]].astype(np.float64) * np.array(ws)
                rep.setdefault("wsm", {})[info["material"]] = ws
            else:
                uvs = g.get("uv0", g.get("uvh"))
                uv = uvs[:, :2][F] if uvs is not None else None
                if uv is not None:
                    uv = uv * np.array([info["uscale"], info["vscale"]]) + np.array([info["uoff"], info["voff"]])
            B.add("T:" + info["material"], dict(info, kind="terrain", cull=False), P, N, uv)
            rep["terrain_triangles"] = rep.get("terrain_triangles", 0) + len(F)
S.export_terrain = export_terrain

# thin the tree layers (27,448 EA trees): every THIN-th item
from kuwaitpkg.pkgfmt import Pkg, get_path  # noqa
_raw = S.export_layers
def export_layers(erp, by, tex, B, rep, skip=None):
    skip = skip or S.LAYERS_SKIP
    import kuwaitpkg.pkgfmt as PF
    orig = PF.get_path
    def gp(node, path):
        v = orig(node, path)
        if path == "instances" and getattr(gp, "tree", False):
            class L: pass
            l = L(); l.items = [] if SKIP_TREES else v.items[::THIN]; return l
        return v
    for r in erp.resources:
        pass
    # mark tree layers by name through a wrapper around Pkg.parse
    rawparse = PF.Pkg.parse
    cur = {"tree": False}
    def mark_iter():
        for r in erp.resources:
            if r.type == "WOInstances":
                gp.tree = "speedtree" in r.name
            yield r
    class E: pass
    e2 = E(); e2.resources = list(mark_iter.__call__()) and None
    # simpler: patch get_path in scene's import scope per resource
    res = erp.resources
    class Wrap(list):
        def __iter__(self):
            for r in list.__iter__(self):
                gp.tree = r.type == "WOInstances" and "speedtree" in r.name
                yield r
    erp.resources = Wrap(res)
    PF.get_path = gp
    try: _raw(erp, by, tex, B, rep, skip)
    finally: PF.get_path = orig; erp.resources = res
S.export_layers = export_layers
S.LAYERS_SKIP = S.LAYERS_SKIP + ("objects_garages_f1_", "objects_garages_classic")

if __name__ == "__main__":
    pkg, out = sys.argv[1], sys.argv[2]
    rep = S.export(Path(pkg), Path(out), int(os.environ.get("MAX_TEX", "1024")))
    print(json.dumps({k: rep[k] for k in ("groups", "triangles", "textures", "wsm", "layers") if k in rep}, indent=1))
