"""The ground under LilSki's small bleachers lowered to their legs (R10, lesson 40; the user, 10 Dec 2026: "Yes, lower
the ground under the 9 bleachers").

R9's crowd audit (`qa/crowd_audit.py`) and close renders: 9 small bleachers (646 people) stood 20 % or more under his
drawn ground, so their lower tiers and front rows were in the grass.  His ground there is a few 17-45 m triangles
(his `land.kn5` grass and our apron `kwt_outfield_sand_01`): they cannot follow a 6 x 4 m stand.

Here, inside the terrain stage (tg_run wraps terraingen.build.assemble, after apron_meet, every surface final), for
each of the bleachers the user agreed (APPROVED, their centres from the audit):
  * the stand is the connected group of `ac_objects_roadam_bleachers` triangles there; its foot level BASE is the
    lowest point of its legs;
  * every ground triangle (his ground, our apron and off-track surfaces) within RAMP_M of the stand's plan is cut
    by one global GRID_M grid (attributes interpolated: no texture shift), and each point sinks to
        y' = y - max(0, y - (BASE - CLEAR_M)) * w,    w = 1 under the stand (+ PAD_M), smoothstep to 0 at RAMP_M,
    so the ground meets the legs and ramps back to his own height.  Ground already lower is not touched; nothing
    rises.  Points outside the ramp never move, so the edges shared with uncut triangles keep their heights (no
    cracks).
The stands, the crowd and the collision are not changed (the collision is behind the barriers: no car goes there).
"""
from __future__ import annotations

import numpy as np

BLEACHERS = "ac_objects_roadam_bleachers"
GROUND = ("ac_land_grassinside", "ac_land_grassoutside", "ac_land_grasstall", "ac_land_grasstallout", "ac_land_land1",
          "ac_land_ltroad", "kwt_outfield", "kwt_offtrack", "kwt_infield", "kwt_gravel")
# the 9 buried bleachers of R9's crowd audit (x, z of the stand's crowd; lap s in the comment)
APPROVED = [(22.9, -302.2),     # s 2,442
            (-12.0, -312.6),    # s 2,476
            (-520.8, 91.2),     # s 3,235
            (-683.8, 217.1),    # s 4,017
            (105.5, -628.4),    # s 5,488
            (112.7, -629.4),    # s 5,495
            (301.7, -510.8),    # s 5,854
            (312.5, -509.3),    # s 5,856
            (443.1, -501.9)]    # s 5,862
NEAR_M = 8.0         # a bleacher group within this of an approved centre is that stand
CELL = 0.5           # plan raster of the stands
PAD_M = 0.75         # full depth this far past the stand's plan
RAMP_M = 8.0         # back to his height this far out
GRID_M = 1.0
COARSE_M = 16.0     # the cut away from the stands (a whole number of GRID_M)
CLEAR_M = 0.03       # the ground this far under the legs' feet
BURIED_M = 0.15      # a stand whose ground stands less than this over its feet is left alone


def _smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _short(s) -> str:
    return str(getattr(s, "material", "")).split("/")[-1].replace(".material", "")


def _stands(B):
    """Connected groups of bleacher triangles (by plan raster), each: (mask origin, mask, base, centre)."""
    from scipy import ndimage
    T = B.pos[B.tri].astype(np.float64)
    out = []
    cen = T.mean(1)[:, [0, 2]]
    for cx, cz in APPROVED:
        m = np.linalg.norm(cen - (cx, cz), axis=1) < NEAR_M + 10.0
        if not m.any():
            out.append(None)
            continue
        Tm = T[m]
        lo = Tm[:, :, [0, 2]].reshape(-1, 2).min(0) - 1
        hi = Tm[:, :, [0, 2]].reshape(-1, 2).max(0) + 1
        shape = tuple((np.ceil((hi - lo) / CELL) + 1).astype(int))
        lab_src = np.zeros(shape, bool)
        P = Tm.reshape(-1, 3)
        # every triangle's corners and centre in the raster
        for q in (P[:, [0, 2]], Tm.mean(1)[:, [0, 2]]):
            ij = np.floor((q - lo) / CELL).astype(int)
            lab_src[ij[:, 0], ij[:, 1]] = True
        lab, n = ndimage.label(ndimage.binary_dilation(lab_src, iterations=2))
        cij = np.floor((np.array([cx, cz]) - lo) / CELL).astype(int)
        # the group under the crowd's centre, else the nearest group
        k = lab[tuple(np.clip(cij, 0, np.array(shape) - 1))]
        if k == 0:
            dist, (ii, jj) = ndimage.distance_transform_edt(lab == 0, return_indices=True)
            c = tuple(np.clip(cij, 0, np.array(shape) - 1))
            k = lab[ii[c], jj[c]]
        mask = (lab == k) & lab_src
        tij = np.floor((Tm.mean(1)[:, [0, 2]] - lo) / CELL).astype(int)
        mine = mask[tij[:, 0], tij[:, 1]]
        base = float(Tm[mine][:, :, 1].min())
        out.append((lo, mask, base, (cx, cz)))
    return out


def lower(table, vertex_normals, tangents) -> dict:
    from scipy import ndimage
    surf = {}
    for _, s, _ in table:
        if s is not None:
            surf.setdefault(_short(s), s)
    if BLEACHERS not in surf:
        return {"skipped": "no bleachers"}
    ground = [s for k, s in surf.items() if k.startswith(GROUND)]
    stands = _stands(surf[BLEACHERS])
    rep = {"stands": [], "approved": len(APPROVED)}
    # one distance field per stand (to its plan), in metres
    fields = []
    for st in stands:
        if st is None:
            rep["stands"].append({"found": False})
            continue
        lo, mask, base, c = st
        pad = int(np.ceil((RAMP_M + 2) / CELL))
        big = np.pad(mask, pad)
        lo2 = lo - pad * CELL
        D = ndimage.distance_transform_edt(~big) * CELL
        fields.append((lo2, D, base, c))
    def weight_and_target(xz):
        """Per point: the strongest stand's weight and its target level (BASE - CLEAR_M)."""
        w = np.zeros(len(xz)); tgt = np.full(len(xz), np.inf)
        for lo2, D, base, c in fields:
            ij = (xz - lo2) / CELL
            inside = (ij[:, 0] >= 0) & (ij[:, 1] >= 0) & (ij[:, 0] < D.shape[0] - 1) & (ij[:, 1] < D.shape[1] - 1)
            if not inside.any():
                continue
            d = np.full(len(xz), np.inf)
            d[inside] = ndimage.map_coordinates(D, ij[inside].T, order=1)
            wi = _smooth(1 - (d - PAD_M) / (RAMP_M - PAD_M))
            better = wi > w
            w = np.where(better, wi, w); tgt = np.where(better, base - CLEAR_M, tgt)
        return w, tgt

    # how buried each stand is: the ground's top over its plan against its feet
    for lo2, D, base, c in fields:
        under = []
        for s in ground:
            T = s.pos[s.tri].astype(np.float64)
            # sample the ground on the stand's plan cells
            ii, jj = np.nonzero(D < PAD_M)
            q = lo2 + (np.c_[ii, jj] + 0.5) * CELL
            near = np.linalg.norm(T.mean(1)[:, [0, 2]] - np.array(c), axis=1) < 60
            for t in T[near]:
                a, b_, cc = t
                v0, v1 = b_ - a, cc - a
                den = v0[0] * v1[2] - v1[0] * v0[2]
                if abs(den) < 1e-12:
                    continue
                v2 = q - a[[0, 2]]
                u = (v2[:, 0] * v1[2] - v1[0] * v2[:, 1]) / den
                v = (v0[0] * v2[:, 1] - v2[:, 0] * v0[2]) / den
                ok = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
                under += list(a[1] + u[ok] * v0[1] + v[ok] * v1[1])
        top = float(np.max(under)) if under else None
        rep["stands"].append({"found": True, "centre": [round(c[0], 1), round(c[1], 1)], "feet": round(base, 2),
                              "ground_top_over_feet_m": None if top is None else round(top - base, 2),
                              "plan_m2": round(float((D < 1e-6).sum()) * CELL * CELL, 1)})
    # stands not buried are left alone
    keep = [f for f, r in zip(fields, [r for r in rep["stands"] if r.get("found")])
            if r["ground_top_over_feet_m"] is not None and r["ground_top_over_feet_m"] > BURIED_M]
    rep["lowered_stands"] = len(keep)
    fields = keep
    if not fields:
        return rep

    moved = {}
    for s in ground:
        V, F = s.pos.astype(np.float64), s.tri
        T = V[F]
        # a triangle is cut if its plan box reaches any stand's ramp
        tlo, thi = T[:, :, [0, 2]].min(1), T[:, :, [0, 2]].max(1)
        sel = np.zeros(len(F), bool)
        for lo2, D, base, c in fields:
            flo = lo2; fhi = lo2 + np.array(D.shape) * CELL
            sel |= (thi[:, 0] >= flo[0]) & (tlo[:, 0] <= fhi[0]) & (thi[:, 1] >= flo[1]) & (tlo[:, 1] <= fhi[1])
        if not sel.any():
            continue
        import apron_meet as AM
        new_pos, new_bary, new_src, new_tri = [], [], [], []
        boxes = [(lo2, lo2 + np.array(D.shape) * CELL) for lo2, D, base, c in fields]

        def near(x0, z0, size):
            return any(x0 + size >= blo[0] and x0 <= bhi[0] and z0 + size >= blo[1] and z0 <= bhi[1]
                       for blo, bhi in boxes)

        def piece(poly0, t, x0, z0, size):
            pc = AM._clip_poly(poly0, x0, x0 + size, z0, z0 + size)
            if len(pc) < 3:
                return
            base_i = len(new_pos)
            for x, z, u, v in pc:
                new_pos.append((x, z)); new_bary.append((1 - u - v, u, v)); new_src.append(t)
            for k in range(1, len(pc) - 1):
                new_tri.append((base_i, base_i + k, base_i + k + 1))
        # two levels (the first build's one 1 m grid over whole 17-183 m triangles made 400 k apron pieces): one global
        # COARSE_M grid, and the global GRID_M grid only inside coarse cells that reach a stand's ramp box.  Where a
        # coarse piece meets fine ones the ground does not move (outside the ramp), so the T-junctions there are flat.
        for t in np.where(sel)[0]:
            a, b, c = T[t]
            poly0 = [(a[0], a[2], 0.0, 0.0), (b[0], b[2], 1.0, 0.0), (c[0], c[2], 0.0, 1.0)]
            xs, zs = T[t, :, 0], T[t, :, 2]
            for gx in range(int(np.floor(xs.min() / COARSE_M)), int(np.floor(xs.max() / COARSE_M)) + 1):
                for gz in range(int(np.floor(zs.min() / COARSE_M)), int(np.floor(zs.max() / COARSE_M)) + 1):
                    X0, Z0 = gx * COARSE_M, gz * COARSE_M
                    if not near(X0, Z0, COARSE_M):
                        piece(poly0, t, X0, Z0, COARSE_M)
                        continue
                    n = int(round(COARSE_M / GRID_M))
                    for i in range(n):
                        for j in range(n):
                            x0, z0 = X0 + i * GRID_M, Z0 + j * GRID_M
                            if x0 > xs.max() or x0 + GRID_M < xs.min() or z0 > zs.max() or z0 + GRID_M < zs.min():
                                continue
                            piece(poly0, t, x0, z0, GRID_M)
        NP, Bw, S = np.array(new_pos), np.array(new_bary), np.array(new_src)
        NT = np.array(new_tri, np.int64)
        e1 = NP[NT[:, 1]] - NP[NT[:, 0]]; e2 = NP[NT[:, 2]] - NP[NT[:, 0]]
        NT = NT[0.5 * np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) > 1e-6]

        def interp(arr):
            if arr is None:
                return None
            return (arr[F[S]].astype(np.float64) * Bw[:, :, None]).sum(1)
        pos = interp(s.pos)
        w, tgt = weight_and_target(pos[:, [0, 2]])
        drop = np.maximum(0.0, pos[:, 1] - tgt) * w
        drop[~np.isfinite(drop)] = 0.0
        pos[:, 1] -= drop
        moved[_short(s)] = {"cut_triangles": int(sel.sum()), "new_triangles": int(len(NT)),
                            "points_lowered": int((drop > 0.005).sum()), "max_drop_m": round(float(drop.max()), 3)}
        keepm = ~sel
        old_used = np.unique(F[keepm])
        remap = -np.ones(len(V), np.int64); remap[old_used] = np.arange(len(old_used))
        out_tri = np.vstack([remap[F[keepm]], NT + len(old_used)])

        def cat(old, new):
            if old is None:
                return None
            return np.vstack([old[old_used].astype(np.float64), new]).astype(old.dtype)
        newcols = {k: interp(getattr(s, k)) for k in ("normal", "tangent", "colour", "uv0", "uv1", "uvh")}
        s.pos = np.vstack([s.pos[old_used].astype(np.float64), pos]).astype(s.pos.dtype)
        for k, v in newcols.items():
            setattr(s, k, cat(getattr(s, k), v))
        s.tri = out_tri.astype(s.tri.dtype)
        key = np.round(s.pos.astype(np.float64) * 1000).astype(np.int64)
        _, weld = np.unique(key, axis=0, return_inverse=True)
        weld = weld.ravel()
        first = np.zeros(weld.max() + 1, np.int64); first[weld[::-1]] = np.arange(len(weld))[::-1]
        n3 = vertex_normals(s.pos[first].astype(np.float64), weld[s.tri])[weld]
        if s.normal is not None:
            s.normal = np.column_stack([n3, s.normal[:, 3]]).astype(s.normal.dtype)
        if s.tangent is not None and s.uv0 is not None:
            s.tangent = tangents(s.pos.astype(np.float64), s.tri, s.uv0[:, :2].astype(np.float64), n3).astype(s.tangent.dtype)
    rep["surfaces"] = moved
    return rep
