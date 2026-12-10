"""Placed objects and cameras against the ground (report only; R11 survey, VISUAL_CLEANUP_PROMPT part B).

Lint's `scene.seating` measured 0 of 0 on every build (KMT H102): it reads each item's mesh from the package, and the
placed objects here (EA's trees, barriers, marshal posts, boards, vehicles) are the game's own models, not in it.
So each item is measured by its origin, which for these models is their base: the gap from the origin to the top of
the drawn ground (every terrain material, 1 m raster, the highest surface within WINDOW_M of the origin) and to the
collision's top.  An item floats if both gaps are over FLOAT_M; it is buried if both are under -BURY_M.

Cameras (replay, TV, hero, intro, art): a camera under the drawn ground or less than CAM_CLEAR_M over it, within
CAM_TREE_M of a tree's trunk, or within CAM_FENCE_M of a barrier item's origin.

Usage: kmt_run.py placed <package dir> <gamedata dir> <out json>
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

CELL_M = 1.0
WINDOW_M = 6.0
FLOAT_M = 0.35
BURY_M = 1.2
CAM_CLEAR_M = 0.3
CAM_TREE_M = 1.5
CAM_FENCE_M = 0.6
GROUNDED = ("marshal_posts", "barriers_static", "speedtrees", "speedtrees_b", "speedtrees_c", "recovery_vehicles",
            "brake_boards", "vehicles", "pit_kit", "objects_functional", "straight_mode")
TREES = ("speedtrees", "speedtrees_b", "speedtrees_c")
CAMERAS = ("cameras", "cameras_hero", "cameras_introplacement", "cameras_pitstop", "cameras_replay_main",
           "cameras_replay_pitbox", "cameras_replay_safety", "cameras_spectator", "artcameras")


def terrain_tris(e):
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "vendor/kuwait-f1-mod/tools/terraingen"))
    from terraingen.verify import mesh_from_erp
    out = []
    for r in e.resources:
        if not r.name.endswith("terrain.idf?context=render"):
            continue
        mm = mesh_from_erp(e, r.name.split(".idf")[0])
        for k in range(len(mm.res.materials)):
            if not mm.res.material_streams[k]:
                continue
            F = mm.material_triangles(k)
            if len(F):
                out.append(mm.stream_group(k)["position"][:, :3][F].astype(np.float64))
    return np.concatenate(out)


class Top:
    """Every drawn ground height per 1 m cell (a few layers: bridges over roads), for a window query."""

    def __init__(self, T, lo, hi):
        sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "vendor/kuwait-f1-mod/tools/terraingen"))
        from terraingen.build import _rasterise_max
        self.lo = lo
        shape = tuple((np.ceil((hi - lo) / CELL_M) + 1).astype(int))
        self.shape = shape
        # split by height bands so a bridge doesn't hide the ground under it: rasterise each triangle into the layer
        # of its own height (coarse 8 m bands), then a query takes the highest layer value within the window
        band = np.floor(T[:, :, 1].mean(1) / 8.0).astype(int)
        self.layers = {}
        for b in np.unique(band):
            H = np.full(shape, -np.inf, np.float32)
            _rasterise_max(T[band == b], lo, shape, CELL_M, H)
            self.layers[int(b)] = H

    def at(self, x, z, y):
        i, j = int(round((x - self.lo[0]) / CELL_M)), int(round((z - self.lo[1]) / CELL_M))
        if not (0 <= i < self.shape[0] and 0 <= j < self.shape[1]):
            return None
        hs = [H[i, j] for H in self.layers.values() if np.isfinite(H[i, j]) and abs(H[i, j] - y) < WINDOW_M]
        return float(max(hs)) if hs else None


def main(pkg, gd, out):
    from egoformats.erp import Erp
    from egoformats.track import CODE
    from scipy.spatial import cKDTree
    from kuwaitpkg import dressing as D
    from kuwaitpkg.lint import Ctx
    from kuwaitpkg.pkgfmt import get_path
    e = Erp.read(Path(pkg) / f"{CODE}.erp")
    cl = list(csv.DictReader(open(Path(gd) / "centerline.csv")))
    S = np.array([float(x["s_m"]) for x in cl])
    C = np.array([[float(x["x"]), -float(x["y"])] for x in cl])
    ct = cKDTree(C)
    items = defaultdict(list)
    for ln in GROUNDED + CAMERAS:
        try:
            its = D.layer_items(e.resources, ln)
        except Exception:
            continue
        for it in its:
            M = D.item_matrix(it)
            if M is None:
                continue
            try:
                model = D.item_model(it) if get_path(it, "overrides.Model.model") is not None else ""
            except Exception:
                model = ""
            items[ln].append((str(get_path(it, "name").value), model, np.asarray(M, float)))
    P = np.array([M[3, :3] for v in items.values() for _, _, M in v])
    T = terrain_tris(e)
    lo = np.minimum(P[:, [0, 2]].min(0), T[:, :, [0, 2]].reshape(-1, 2).min(0)) - 2
    hi = np.maximum(P[:, [0, 2]].max(0), T[:, :, [0, 2]].reshape(-1, 2).max(0)) + 2
    top = Top(T, lo, hi)
    del T
    cx = Ctx(Path(pkg), Path(gd))

    def where(x, z):
        d, k = ct.query([x, z])
        return round(float(S[k])), round(float(d), 1)

    rep = {"grounded": {}, "floating": [], "buried": [], "no_ground": Counter()}
    for ln in GROUNDED:
        n = 0
        for name, model, M in items.get(ln, []):
            x, y, z = M[3, :3]
            g = top.at(x, z, y)
            c, _ = cx.top(x, z, y, window=WINDOW_M)
            gaps = [y - h for h in (g, c) if h is not None]
            if not gaps:
                rep["no_ground"][ln] += 1
                continue
            n += 1
            s, off = where(x, z)
            row = {"layer": ln, "model": model.rsplit("/", 1)[-1], "s": s, "off_m": off,
                   "drawn_gap_m": None if g is None else round(y - g, 2),
                   "collision_gap_m": None if c is None else round(y - c, 2), "xyz": [round(float(v), 1) for v in (x, y, z)]}
            if min(gaps) > FLOAT_M:
                rep["floating"].append(row)
            elif max(gaps) < -BURY_M:
                rep["buried"].append(row)
        rep["grounded"][ln] = n
    trees = np.array([M[3, [0, 2]] for ln in TREES for _, _, M in items.get(ln, [])]) if any(items.get(t) for t in TREES) else np.zeros((0, 2))
    tt = cKDTree(trees) if len(trees) else None
    fences = np.array([M[3, [0, 2]] for _, _, M in items.get("barriers_static", [])])
    ft = cKDTree(fences) if len(fences) else None
    cams = []
    ncam = 0
    for ln in CAMERAS:
        for name, model, M in items.get(ln, []):
            ncam += 1
            x, y, z = M[3, :3]
            g = top.at(x, z, y)
            why = []
            if g is not None and y - g < CAM_CLEAR_M:
                why.append(f"{y - g:+.2f} m over the drawn ground")
            if tt is not None:
                d, _ = tt.query([x, z])
                if d < CAM_TREE_M:
                    why.append(f"{d:.1f} m from a tree")
            if ft is not None:
                d, _ = ft.query([x, z])
                if d < CAM_FENCE_M:
                    why.append(f"{d:.1f} m from a barrier item")
            if why:
                s, off = where(x, z)
                cams.append({"layer": ln, "name": name, "s": s, "off_m": off, "why": why,
                             "xyz": [round(float(v), 1) for v in (x, y, z)]})
    rep["cameras"] = {"measured": ncam, "flagged": cams}
    rep["no_ground"] = dict(rep["no_ground"])
    summ = {"grounded_measured": rep["grounded"], "floating": len(rep["floating"]), "buried": len(rep["buried"]),
            "floating_by_layer": dict(Counter(r["layer"] for r in rep["floating"])),
            "buried_by_layer": dict(Counter(r["layer"] for r in rep["buried"])),
            "cameras_measured": ncam, "cameras_flagged": len(cams), "no_ground": rep["no_ground"]}
    rep["summary"] = summ
    Path(out).write_text(json.dumps(rep, indent=1))
    print(json.dumps(summ, indent=1))
    return 0 if ncam and sum(rep["grounded"].values()) else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
