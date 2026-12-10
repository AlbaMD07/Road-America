"""The podium crowd stood on the ground (R10, lesson 40).

functional.podium_onto_stage (lesson 11) moved Bahrain's podium-crowd zones rigidly with the podium onto LilSki's
Victory Circle and set every zone to one height, the forecourt's (FORECOURT_UP, 3.05 m under the timing line).  The
zones reach 11-93 m from the road over the paddock and his access road, which rise from the forecourt: R9's crowd audit
found all 624 under the drawn ground (the apron, his access road, the pit and paddock tarmac 0.7-3.6 m over their
heads; feet 1.5-4.5 m down): at the podium ceremony nobody would be seen.

Here each member's feet go onto the top GROUND surface at its plan position (its zone's transform has no tilt: the
height is the member's own y).  Ground is our run-off, apron, pit and paddock and his land and access roads; never
the race road, a roof or an object.  Members whose new place has an object surface within HEAD_M over the feet are
counted (inside something) and reported.
"""
from __future__ import annotations

import math
import struct
from collections import Counter
from pathlib import Path

import numpy as np

HIP_M = 0.92
HEAD_M = 2.2
CELL = 2.0
GROUND = ("kwt_outfield", "kwt_offtrack", "kwt_infield", "kwt_gravel", "kwt_pit", "kwt_paddock", "kwt_tarmac_runoff",
          "ac_land_", "ac_lilski_road_america_tso")
ROAD = ("kwt_track", "kwt_kerb", "kwt_line", "kwt_drs", "kwt_grid")


def _terrain(e, near_xz, radius=8.0):
    from kuwaitpkg import trackside as TS
    import sys
    sys.path.insert(0, str(Path(TS.__file__).resolve().parents[2] / "terraingen"))
    from terraingen.verify import mesh_from_erp
    from scipy.spatial import cKDTree
    kd = cKDTree(near_xz)
    tris, mats = [], []
    for r in e.resources:
        if not r.name.endswith("terrain.idf?context=render"):
            continue
        mm = mesh_from_erp(e, r.name.split(".idf")[0])
        for k, name in enumerate(mm.res.materials):
            if not mm.res.material_streams[k]:
                continue
            F = mm.material_triangles(k)
            if not len(F):
                continue
            T = mm.stream_group(k)["position"][:, :3][F].astype(float)
            c = T.mean(1)[:, [0, 2]]
            rad = np.linalg.norm(T[:, :, [0, 2]] - c[:, None], axis=2).max(1)
            d, _ = kd.query(c, distance_upper_bound=200.0)
            keep = d <= rad + radius
            if keep.any():
                tris.append(T[keep])
                mats += [name.rsplit("/", 1)[-1].removesuffix(".material")] * int(keep.sum())
    return np.concatenate(tris), np.array(mats)


def _heights(T, mats, xz):
    """Per point: every surface height under it with its material."""
    from collections import defaultdict
    grid = defaultdict(list)
    lo, hi = T[:, :, [0, 2]].min(1), T[:, :, [0, 2]].max(1)
    for t in range(len(T)):
        for gx in range(int(math.floor(lo[t, 0] / CELL)), int(math.floor(hi[t, 0] / CELL)) + 1):
            for gz in range(int(math.floor(lo[t, 1] / CELL)), int(math.floor(hi[t, 1] / CELL)) + 1):
                grid[(gx, gz)].append(t)
    out = []
    for p in xz:
        hs = []
        for t in grid.get((int(math.floor(p[0] / CELL)), int(math.floor(p[1] / CELL))), []):
            A, B, C = T[t]
            v0, v1 = B - A, C - A
            den = v0[0] * v1[2] - v1[0] * v0[2]
            if abs(den) < 1e-12:
                continue
            q = (p[0] - A[0], p[1] - A[2])
            a = (q[0] * v1[2] - v1[0] * q[1]) / den
            b = (v0[0] * q[1] - q[0] * v0[2]) / den
            if a < -1e-6 or b < -1e-6 or a + b > 1 + 1e-6:
                continue
            hs.append((A[1] + a * v0[1] + b * v1[1], str(mats[t])))
        out.append(hs)
    return out


def ground_podium_crowd(e, res, code) -> dict:
    from kuwaitpkg import dressing as D
    from kuwaitpkg import trackside as TS
    from kuwaitpkg.pkgfmt import Pkg, Val, get_path
    from egoformats.erp import Resource
    from kuwaitpkg.assemble import pkg_bytes_fresh
    li = next(i for i, r in enumerate(res) if r.name.endswith(f"{code}-podium-crowd.layer"))
    ci = next(i for i, r in enumerate(res) if r.name == TS.OUR_CROWD)
    zm = {}
    for it in get_path(Pkg.parse(res[li].fragments[0].data()).root, "instances").items:
        zi = get_path(it, "overrides.CrowdZone.id")
        if zi is not None:
            zm[int(zi.as_int())] = D.item_matrix(it)
    crowd = Pkg.parse(res[ci].fragments[0].data())
    mem = []
    for z in get_path(crowd.root, "zones").items:
        zid = int(get_path(z, "id").as_int())
        if zid in zm:
            for m in get_path(z, "members").items:
                p = np.array(struct.unpack("<4f", get_path(m, "position").value))
                mem.append((m, p, zm[zid]))
    if not mem:
        return {"skipped": "no podium crowd"}
    W = np.array([(np.r_[p[:3], 1.0] @ M)[:3] for _, p, M in mem])
    T, mats = _terrain(e, W[:, [0, 2]])
    H = _heights(T, mats, W[:, [0, 2]])
    moves, inside, none, on = [], 0, 0, Counter()
    for (m, p, M), w, hs in zip(mem, W, H):
        g = [(h, k) for h, k in hs if k.startswith(GROUND) and not k.startswith(ROAD)]
        if not g:
            none += 1
            continue
        top, mat = max(g)
        on[mat] += 1
        feet_new = top
        dy = feet_new - (w[1] - HIP_M)
        moves.append(dy)
        if any(top + 0.3 < h < top + HEAD_M and not k.startswith(GROUND) for h, k in hs):
            inside += 1
        p2 = p.copy()
        p2[1] += dy                                     # the zone has no tilt: world y moves with local y
        m.set("position", Val(get_path(m, "position").ty, struct.pack("<4f", *map(float, p2))))
    res[ci] = Resource.like(res[ci].name, res[ci], [pkg_bytes_fresh(crowd)])
    mv = np.array(moves)
    return {"members": len(mem), "moved": len(mv), "no_ground_found": none, "inside_something_after": inside,
            "lift_m": {"p1": round(float(np.percentile(mv, 1)), 2), "median": round(float(np.median(mv)), 2),
                       "p99": round(float(np.percentile(mv, 99)), 2)},
            "on": dict(on.most_common(6))}
