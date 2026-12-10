"""His ground never stands over our drawn ground (R11, lesson 44).

tg_run cuts his ground's triangles whose centre lies over our drawn ground; a triangle on the edge keeps its corners
inside, sunk only HIS_GROUND_SINK_M (0.05 m).  Where his land stood higher than our surface there, its corner poked up
through it: R10's seam scan (`qa/seams.py`) found his LAND1 0.43 m over our tarmac run-off for 13.5 m at s 5,226 R,
6.9 m from the centre (the black wedge by the kerb in the lap renders), and over the grass band at the road's edge at
s 4,940 and 5,311-5,379.

Here, in the terrain stage where every surface is final, every vertex of his ground (ac_land_*) that lies over our
drawn ground (road, kerbs, lines, run-off, gravel, pit, paddock, the grass band: never the apron, which is filler),
inside it by at least one raster cell, and stands over it by less than OVER_MAX_M, goes UNDER_M under our surface.
The triangle then dives under ours at our edge: no wedge.  A vertex more than OVER_MAX_M over ours is a bridge or
his bank (s 1,578's 4.6 m abutment) and is left.  Render only: the collision is not changed (ours is what it matches).
"""
from __future__ import annotations

import numpy as np

HIS = "ac_land_"
OURS = ("kwt_track", "kwt_kerb", "kwt_line", "kwt_decal", "kwt_offtrack", "kwt_gravel", "kwt_pit", "kwt_paddock",
        "kwt_infield", "kwt_tarmac_runoff", "kwt_grid", "kwt_drs")
CELL = 0.5
UNDER_M = 0.05
OVER_MAX_M = 1.0


def _short(s) -> str:
    return str(getattr(s, "material", "")).split("/")[-1].replace(".material", "")


def meet(table, rasterise_max, vertex_normals, tangents) -> dict:
    from scipy import ndimage
    surf = [s for _, s, _ in table if s is not None]
    ours = [s for s in surf if _short(s).startswith(OURS)]
    his = [s for s in surf if _short(s).startswith(HIS)]
    if not ours or not his:
        return {"skipped": "no surfaces", "ours": len(ours), "his": len(his)}
    P = np.concatenate([s.pos[s.tri] for s in ours])
    lo = P.reshape(-1, 3)[:, [0, 2]].min(0) - 2
    hi = P.reshape(-1, 3)[:, [0, 2]].max(0) + 2
    shape = tuple((np.ceil((hi - lo) / CELL) + 1).astype(int))
    H = np.full(shape, -np.inf, np.float32)
    for s in ours:
        rasterise_max(s.pos[s.tri].astype(np.float64), lo, shape, CELL, H)
    inside = ndimage.binary_erosion(np.isfinite(H), iterations=1)      # a cell in from our edge
    Hf = np.where(np.isfinite(H), H, 0).astype(np.float64)
    rep = {"surfaces": {}, "lowered_vertices": 0}
    for s in his:
        p = s.pos.astype(np.float64)
        ij = np.floor((p[:, [0, 2]] - lo) / CELL + 0.5).astype(np.int64)
        ok = (ij >= 0).all(1) & (ij < np.array(shape)).all(1)
        inn = np.zeros(len(p), bool)
        inn[ok] = inside[ij[ok, 0], ij[ok, 1]]
        if not inn.any():
            continue
        q = ((p[:, [0, 2]] - lo) / CELL).T
        h = ndimage.map_coordinates(Hf, q, order=1, mode="nearest")
        over = p[:, 1] - h
        mv = inn & (over > -UNDER_M) & (over < OVER_MAX_M)
        if not mv.any():
            continue
        p[mv, 1] = h[mv] - UNDER_M
        s.pos = p.astype(s.pos.dtype)
        key = np.round(p * 1000).astype(np.int64)
        _, weld = np.unique(key, axis=0, return_inverse=True)
        weld = weld.ravel()
        first = np.zeros(weld.max() + 1, np.int64)
        first[weld[::-1]] = np.arange(len(weld))[::-1]
        n3 = vertex_normals(p[first], weld[s.tri])[weld]
        # only the vertices of triangles that touch a moved one take new normals: his authored shading stays elsewhere
        wm = np.zeros(weld.max() + 1, bool); wm[weld[mv]] = True
        touch = wm[weld[s.tri]].any(1)
        nv = np.zeros(len(p), bool); nv[np.unique(s.tri[touch])] = True
        if s.normal is not None:
            n_old = s.normal.astype(np.float64)
            n_new = n_old.copy(); n_new[nv, :3] = n3[nv]
            s.normal = n_new.astype(s.normal.dtype)
            n3 = n_new[:, :3]
        if s.tangent is not None and s.uv0 is not None:
            t_new = tangents(p, s.tri, s.uv0[:, :2].astype(np.float64), n3)
            t_old = s.tangent.astype(np.float64)
            t_old[nv] = t_new[nv]
            s.tangent = t_old.astype(s.tangent.dtype)
        rep["surfaces"][_short(s)] = {"lowered": int(mv.sum()), "max_drop_m": round(float((over[mv] + UNDER_M).max()), 3),
                                      "p95_drop_m": round(float(np.percentile(over[mv] + UNDER_M, 95)), 3),
                                      "left_over_max": int((inn & (over >= OVER_MAX_M)).sum())}
        rep["lowered_vertices"] += int(mv.sum())
    return rep
