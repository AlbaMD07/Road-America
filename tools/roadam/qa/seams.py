"""Every ground seam a driver can see, measured on a built package (R11; docs/VISUAL_CLEANUP_PROMPT.md B1-B4).

The drawn ground (our road, kerbs, run-off, gravel, apron, pit, paddock and LilSki's land and access roads; never an
object) is rasterised at CELL_M: per cell, the top surface's height and material.  Where two neighbouring cells have
different top materials, the height step between them is measured against the slope on each side
    step = |h(b) - h(a)| - max(|h(a) - h(a-1)|, |h(b+1) - h(b)|)      (along each grid axis)
so a bank's own fall is not a seam.  A step over STEP_M is a seam: from a low camera a black line, a ledge or a slot.
Seam cells are grouped (8-connected) and each group is reported by lap s, side, distance from the road's centre, its
length, its worst step, and the two materials (which one stands over which).  Also measured: where our apron is the top
surface with LilSki's ground under it by more than COVER_M (it hovers over his land: R10's s 3,840 L).

A seam counts as **seen** when a driver's eye (EYE_M over the road at the nearest centreline point) sees it over
the collision's walls (`hybrid_collision.obj`, COL_Wall and COL_PitWall): each wall the sight line crosses blocks up to
WALL_SEEN_M over its foot (rails and concrete; a catch fence above that is see-through).  A seam behind a rail and
lower than the sight line is hidden (R10's renders: none of the 1 m ledges 30-50 m out behind the rail was visible).

    python kmt_run.py seams <package dir> <gamedata dir> <out json> [<hybrid_collision.obj>] [band m, default 150]
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

CELL_M = 0.5
STEP_M = 0.15
COVER_M = 0.3
COPLANAR_M = 0.03
HIS = "ac_land_"
OURS = ("kwt_outfield", "kwt_offtrack", "kwt_infield", "kwt_gravel", "kwt_track", "kwt_kerb", "kwt_pit",
        "kwt_paddock", "kwt_tarmac_runoff", "kwt_line")
APRON = "kwt_outfield_sand_01"
EYE_M = 1.1
WALL_SEEN_M = 1.0
SAMPLES = 40


class Sight:
    def __init__(self, obj, C3):
        from scipy.spatial import cKDTree
        sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "vendor/kuwait-f1-mod/tools/terraingen"))
        from terraingen.objload import load_obj
        pts, top = [], []
        for p in load_obj(obj):
            if p.obj not in ("COL_Wall", "COL_PitWall"):
                continue
            for t in p.v[p.f]:
                o = np.argsort(t[:, 1])
                lo = t[o[:2]]
                n = max(2, int(np.linalg.norm(lo[1, [0, 2]] - lo[0, [0, 2]]) / 0.5) + 1)
                f = np.linspace(0, 1, n)[:, None]
                q = lo[0] + (lo[1] - lo[0]) * f
                pts.append(q)
                top.append(np.minimum(q[:, 1] + WALL_SEEN_M, t[:, 1].max()))
        P = np.concatenate(pts)
        self.kd = cKDTree(P[:, [0, 2]])
        self.top = np.concatenate(top)
        self.C3 = C3
        self.ct = cKDTree(C3[:, [0, 2]])

    def seen(self, x, z, h):
        _, i = self.ct.query([x, z])
        E = self.C3[i] + [0, EYE_M, 0]
        d = np.hypot(x - E[0], z - E[2])
        if d < 1:
            return True
        n = int(d / 0.5)
        f = np.linspace(0.02, 0.98, n)
        Q = np.c_[E[0] + (x - E[0]) * f, E[2] + (z - E[2]) * f]
        line = E[1] + (h - E[1]) * f
        for k, idx in enumerate(self.kd.query_ball_point(Q, 0.6)):
            if idx and self.top[idx].max() > line[k]:
                return False
        return True


def ground_tris(e, code):
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "vendor/kuwait-f1-mod/tools/terraingen"))
    from terraingen.verify import mesh_from_erp
    out = {}
    for r in e.resources:
        if not r.name.endswith("terrain.idf?context=render"):
            continue
        mm = mesh_from_erp(e, r.name.split(".idf")[0])
        for k, name in enumerate(mm.res.materials):
            short = name.rsplit("/", 1)[-1].removesuffix(".material")
            if not (short.startswith(HIS) or short.startswith(OURS)) or not mm.res.material_streams[k]:
                continue
            F = mm.material_triangles(k)
            if len(F):
                T = mm.stream_group(k)["position"][:, :3][F].astype(np.float64)
                out.setdefault(short, []).append(T)
    return {k: np.concatenate(v) for k, v in out.items()}


def main(pkg, gd, out, obj=None, band="150"):
    from egoformats.erp import Erp
    from egoformats.track import CODE
    from scipy import ndimage
    from scipy.spatial import cKDTree
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "vendor/kuwait-f1-mod/tools/terraingen"))
    from terraingen.build import _rasterise_max
    band = float(band)
    cl = list(csv.DictReader(open(Path(gd) / "centerline.csv")))
    S = np.array([float(x["s_m"]) for x in cl])
    C = np.array([[float(x["x"]), -float(x["y"])] for x in cl])
    C3 = np.array([[float(x["x"]), float(x["z"]), -float(x["y"])] for x in cl])
    sight = Sight(obj, C3) if obj else None
    e = Erp.read(Path(pkg) / f"{CODE}.erp")
    G = ground_tris(e, CODE)
    names = sorted(G)
    lo = C.min(0) - band
    shape = tuple((np.ceil((C.max(0) + band - lo) / CELL_M) + 1).astype(int))
    # cells within the band of the lap
    gi, gj = np.meshgrid(np.arange(shape[0]), np.arange(shape[1]), indexing="ij")
    xz = np.stack([lo[0] + gi * CELL_M, lo[1] + gj * CELL_M], -1).reshape(-1, 2)
    ct = cKDTree(C)
    dist, near = ct.query(xz, distance_upper_bound=band)
    inband = np.isfinite(dist).reshape(shape)
    top = np.full(shape, -np.inf, np.float32)
    second = np.full(shape, -np.inf, np.float32)
    mat = np.full(shape, -1, np.int16)
    mat2 = np.full(shape, -1, np.int16)
    his_any = np.full(shape, -np.inf, np.float32)
    for k, n in enumerate(names):
        H = np.full(shape, -np.inf, np.float32)
        _rasterise_max(G[n], lo, shape, CELL_M, H)
        if n.startswith(HIS):
            his_any = np.maximum(his_any, H)
        hi = H > top
        sec_new = np.where(hi, top, np.maximum(second, H))
        mat2 = np.where(hi, mat, np.where(H > second, k, mat2))
        second = sec_new
        mat = np.where(hi, k, mat)
        top = np.where(hi, H, top)
        del H
    ok = inband & np.isfinite(top)
    seam = np.zeros(shape, bool)
    worst = np.zeros(shape, np.float32)
    pair = {}
    for ax in (0, 1):
        h = top
        def sh(a, d):
            return np.roll(a, -d, axis=ax)
        hb, ha_prev, hb_next = sh(h, 1), sh(h, -1), sh(h, 2)
        mb = sh(mat, 1)
        okp = ok & sh(ok, 1) & sh(ok, -1) & sh(ok, 2) & (mat != mb) & (mat >= 0) & (mb >= 0)
        with np.errstate(invalid="ignore"):
            st = np.abs(hb - h) - np.maximum(np.abs(h - ha_prev), np.abs(hb_next - hb))
        st = np.where(okp, st, 0)
        hit = st > STEP_M
        seam |= hit
        worst = np.maximum(worst, np.where(hit, st, 0))
        for i, j in zip(*np.where(hit)):
            a, b = int(mat[i, j]), int(mb[i, j])
            hi_, lo_ = (a, b) if h[i, j] > hb[i, j] else (b, a)
            pair[(i, j)] = (names[hi_], names[lo_])
    cover = ok & (mat == (names.index(APRON) if APRON in names else -9)) & np.isfinite(his_any) & (top - his_any > COVER_M)
    # his and ours within COPLANAR_M over the same cell: two surfaces fighting (flicker in game; the R10 pit-entry slashes)
    his_ids = np.array([n.startswith(HIS) for n in names] + [False])
    copl = ok & (mat >= 0) & (mat2 >= 0) & (top - second < COPLANAR_M) & (his_ids[mat] != his_ids[mat2])
    clab, _n = ndimage.label(copl, structure=np.ones((3, 3)))
    coplanar = []
    for g, sl in enumerate(ndimage.find_objects(clab), start=1):
        m = clab[sl] == g
        if m.sum() * CELL_M ** 2 < 2:
            continue
        ii, jj = np.where(m)
        P = np.stack([lo[0] + (ii + sl[0].start) * CELL_M, lo[1] + (jj + sl[1].start) * CELL_M], 1)
        d, k = ct.query(P)
        coplanar.append({"s": round(float(S[int(k[np.argmin(d)])])), "off_m": round(float(d.min()), 1),
                         "area_m2": round(float(m.sum() * CELL_M ** 2), 1),
                         "pair": names[int(mat[ii[0] + sl[0].start, jj[0] + sl[1].start])] + " / " +
                                 names[int(mat2[ii[0] + sl[0].start, jj[0] + sl[1].start])]})
    coplanar.sort(key=lambda x: -x["area_m2"])
    lab, n = ndimage.label(seam, structure=np.ones((3, 3)))
    groups = []
    for g, sl in enumerate(ndimage.find_objects(lab), start=1):
        m = lab[sl] == g
        ii, jj = np.where(m)
        ii, jj = ii + sl[0].start, jj + sl[1].start
        P = np.stack([lo[0] + ii * CELL_M, lo[1] + jj * CELL_M], 1)
        d, k = ct.query(P)
        kk = int(k[np.argmin(d)])
        t = C[min(kk + 1, len(C) - 1)] - C[max(kk - 1, 0)]
        c = P.mean(0)
        side = "L" if (t[0] * (c[1] - C[kk, 1]) - t[1] * (c[0] - C[kk, 0])) > 0 else "R"   # as the render views name them
        pc = Counter(pair[(a, b)] for a, b in zip(ii, jj) if (a, b) in pair)
        seen = None
        if sight is not None:
            pick = np.linspace(0, len(ii) - 1, min(SAMPLES, len(ii))).astype(int)
            seen = round(float(np.mean([sight.seen(P[q, 0], P[q, 1], float(top[ii[q], jj[q]])) for q in pick])), 2)
        groups.append({"s": round(float(S[kk])), "side": side, "off_m": round(float(d.min()), 1),
                       "length_m": round(len(ii) * CELL_M, 1), "max_step_m": round(float(worst[ii, jj].max()), 2),
                       "over_under": " / ".join(pc.most_common(1)[0][0]) if pc else "",
                       "seen": seen, "xz": [round(float(c[0]), 1), round(float(c[1]), 1)]})
    groups.sort(key=lambda x: -x["length_m"] * x["max_step_m"])
    near60 = [x for x in groups if x["off_m"] <= 60]
    vis = [x for x in groups if x["seen"] is not None and x["seen"] >= 0.3]
    clab, cn = ndimage.label(cover)
    covers = []
    for g, sl in enumerate(ndimage.find_objects(clab), start=1):
        m = clab[sl] == g
        if m.sum() * CELL_M ** 2 < 25:
            continue
        ii, jj = np.where(m)
        ii, jj = ii + sl[0].start, jj + sl[1].start
        P = np.stack([lo[0] + ii * CELL_M, lo[1] + jj * CELL_M], 1)
        d, k = ct.query(P)
        gap = (top - his_any)[ii, jj]
        covers.append({"s": round(float(S[int(k[np.argmin(d)])])), "off_m": round(float(d.min()), 1),
                       "area_m2": round(float(m.sum() * CELL_M ** 2)), "max_over_m": round(float(gap.max()), 2)})
    covers.sort(key=lambda x: -x["area_m2"])
    summ = {"cells_m": CELL_M, "step_m": STEP_M, "seam_groups": len(groups), "seam_length_m": round(float(seam.sum() * CELL_M)),
            "within_60m": {"groups": len(near60), "length_m": round(sum(x["length_m"] for x in near60))},
            "seen_from_the_road": {"groups": len(vis), "length_m": round(sum(x["length_m"] for x in vis)),
                                   "length_over_0.5m_m": round(sum(x["length_m"] for x in vis if x["max_step_m"] > 0.5)),
                                   "by_pair": dict(Counter(x["over_under"] for x in vis).most_common(10))},
            "by_pair": dict(Counter(x["over_under"] for x in groups).most_common(12)),
            "his_ours_coplanar": {"patches_over_2m2": len(coplanar), "area_m2": round(sum(x["area_m2"] for x in coplanar)),
                                  "within_30m_m2": round(sum(x["area_m2"] for x in coplanar if x["off_m"] <= 30)),
                                  "by_pair": dict(Counter(x["pair"] for x in coplanar).most_common(8))},
            "apron_over_his": {"patches_over_25m2": len(covers), "area_m2": round(sum(x["area_m2"] for x in covers)),
                               "within_60m_m2": round(sum(x["area_m2"] for x in covers if x["off_m"] <= 60))}}
    Path(out).write_text(json.dumps({"summary": summ, "seams": groups, "apron_over_his": covers, "coplanar": coplanar}, indent=0))
    np.savez_compressed(str(Path(out).with_suffix(".npz")), seam=seam, worst=worst, cover=cover, lo=lo, cell=CELL_M)
    print(json.dumps(summ, indent=1))
    print("worst seen:", json.dumps(vis[:25]))


if __name__ == "__main__":
    main(*sys.argv[1:])
