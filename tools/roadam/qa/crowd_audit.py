"""Crowd audit (R10; the user, 10 Dec 2026: "CROWD IN UNUSUAL PLACES"): every crowd member in the package, measured.

For each member of every CrowdZone (grandstand, standing and marshal crowd), in the world (zone transform x member
position; EA's members stand at hip height, HIP_M over their feet):
  below      the highest drawn surface under the member's feet (within LOOK_UP_M over them): its height under the
             feet (the gap: > 0 floating, < 0 sunk) and its material;
  over       the lowest drawn surface over the head (within ROOF_M): a covered seat, or a person inside something;
  road       distance from the race road's edge (centreline minus its half width on that side);
  facing     the angle between the member's facing and the direction to the nearest point of the track.
Faults, by kind: floating (gap > FLOAT_M), sunk (gap < -SINK_M), nothing below, on a non-seat material (track, run-off,
gravel, pit, paddock, his ground, roofs and objects), on the road or within ROAD_M of it, inside something (a
surface within INSIDE_M over the head that is not a bleacher roof), facing away (> FACE_DEG from the track).
    python crowd_audit.py <package dir> <gamedata dir> <out json>          (kmt_run: CODE)"""
from __future__ import annotations

import csv, json, math, sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HIP_M, LOOK_UP_M, ROOF_M, INSIDE_M = 0.92, 0.6, 6.0, 0.9
FLOAT_M, SINK_M, ROAD_M, FACE_DEG = 0.15, 0.15, 3.0, 100.0
CELL = 2.0
SEAT = ("bleachers",)
ROAD = ("kwt_track", "kwt_kerb", "kwt_line", "kwt_drs", "kwt_grid")
RUNOFF = ("kwt_gravel", "kwt_offtrack", "kwt_infield", "kwt_outfield", "kwt_tarmac_runoff")
PIT = ("kwt_pit", "kwt_paddock")


def kind_of(mat: str) -> str:
    m = mat.lower()
    if any(k in m for k in SEAT):
        return "seat"
    if m.startswith(ROAD):
        return "road"
    if m.startswith(PIT):
        return "pit/paddock"
    if m.startswith(RUNOFF):
        return "run-off/ground"
    if m.startswith("ac_land"):
        return "his ground"
    return "object"


def main(pkg, gd, out):
    from egoformats.erp import Erp
    from egoformats.track import CODE
    from kuwaitpkg import dressing as D
    from kuwaitpkg import trackside as TS
    from kuwaitpkg.pkgfmt import Pkg, get_path
    sys.path.insert(0, str(Path(TS.__file__).resolve().parents[2] / "terraingen"))
    from terraingen.verify import mesh_from_erp
    import struct
    e = Erp.read(Path(pkg) / f"{CODE}.erp")
    res = e.resources
    # zones: id -> (matrix, layer)
    zm = {}
    for r in res:
        if r.type == "WOInstances" and r.name.endswith("crowd.layer"):
            for it in get_path(Pkg.parse(r.fragments[0].data()).root, "instances").items:
                zi = get_path(it, "overrides.CrowdZone.id")
                if zi is None:
                    continue
                zm[int(zi.as_int())] = (D.item_matrix(it), r.name.rsplit("/", 1)[-1].split(f"{CODE}-", 1)[-1].removesuffix(".layer"))
    cr = next(r for r in res if r.name == TS.OUR_CROWD)
    P, Y, L = [], [], []
    for z in get_path(Pkg.parse(cr.fragments[0].data()).root, "zones").items:
        zid = int(get_path(z, "id").as_int())
        if zid not in zm:
            continue
        M, layer = zm[zid]
        for m in get_path(z, "members").items:
            p = struct.unpack("<4f", get_path(m, "position").value)[:3]
            q = struct.unpack("<4f", get_path(m, "orientation").value)
            w = (np.r_[p, 1.0] @ M)[:3]
            yaw = 2 * math.atan2(q[1], q[3]) + math.atan2(M[2, 0], M[0, 0]) * 0   # members' yaw (zones: no rotation)
            P.append(w); Y.append(yaw); L.append(layer + (":seats" if zid >= 5000000 else ":kmt"))
    P, Y = np.array(P), np.array(Y)
    feet = P[:, 1] - HIP_M
    # drawn surfaces near the crowd
    from scipy.spatial import cKDTree
    mt = cKDTree(P[:, [0, 2]])
    tris, mats = [], []
    for r in res:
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
            d, _ = mt.query(c, distance_upper_bound=60.0)
            keep = d <= rad + CELL
            if keep.any():
                tris.append(T[keep]); mats += [name.rsplit("/", 1)[-1].removesuffix(".material")] * int(keep.sum())
    T = np.concatenate(tris)
    mats = np.array(mats)
    grid = defaultdict(list)
    lo = T[:, :, [0, 2]].min(1); hi = T[:, :, [0, 2]].max(1)
    for t in range(len(T)):
        for gx in range(int(math.floor(lo[t, 0] / CELL)), int(math.floor(hi[t, 0] / CELL)) + 1):
            for gz in range(int(math.floor(lo[t, 1] / CELL)), int(math.floor(hi[t, 1] / CELL)) + 1):
                grid[(gx, gz)].append(t)
    # track
    cl = list(csv.DictReader(open(Path(gd) / "centerline.csv", newline="")))
    C = np.array([[float(r["x"]), float(r["z"]), -float(r["y"])] for r in cl])
    S = np.array([float(r["s_m"]) for r in cl])
    WL = np.array([float(r["width_left_m"]) for r in cl]); WR = np.array([float(r["width_right_m"]) for r in cl])
    ct = cKDTree(C[:, [0, 2]])
    rows, faults = [], defaultdict(list)
    for n, (p, f, yaw, layer) in enumerate(zip(P, feet, Y, L)):
        cand = grid.get((int(math.floor(p[0] / CELL)), int(math.floor(p[2] / CELL))), [])
        hs, ms = [], []
        for t in cand:
            A, B, Cc = T[t]
            v0, v1, v2 = B - A, Cc - A, np.array([p[0], 0, p[2]]) - A
            den = v0[0] * v1[2] - v1[0] * v0[2]
            if abs(den) < 1e-12:
                continue
            a = (v2[0] * v1[2] - v1[0] * v2[2]) / den
            b = (v0[0] * v2[2] - v2[0] * v0[2]) / den
            if a < -1e-6 or b < -1e-6 or a + b > 1 + 1e-6:
                continue
            hs.append(A[1] + a * v0[1] + b * v1[1]); ms.append(mats[t])
        hs = np.array(hs)
        under = np.flatnonzero(hs <= f + LOOK_UP_M)
        over = np.flatnonzero((hs > f + LOOK_UP_M) & (hs < f + ROOF_M))
        bi = under[np.argmax(hs[under])] if len(under) else None
        oi = over[np.argmin(hs[over])] if len(over) else None
        gap = float(f - hs[bi]) if bi is not None else None
        bm = str(ms[bi]) if bi is not None else ""
        om = str(ms[oi]) if oi is not None else ""
        oh = float(hs[oi] - f) if oi is not None else None
        d, i = ct.query(p[[0, 2]])
        t = C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]
        side = np.sign(t[2] * (p[0] - C[i, 0]) - t[0] * (p[2] - C[i, 2]))
        road = float(d - (WL[i] if side > 0 else WR[i]))
        to = C[i][[0, 2]] - p[[0, 2]]
        fa = np.array([math.sin(yaw), math.cos(yaw)])
        ang = float(np.degrees(np.arccos(np.clip(fa @ to / max(np.linalg.norm(to), 1e-6), -1, 1))))
        row = {"i": n, "layer": layer, "s": round(float(S[i]), 0), "xyz": [round(float(v), 2) for v in p],
               "gap_m": None if gap is None else round(gap, 2), "below": bm, "below_kind": kind_of(bm) if bm else "",
               "over_m": None if oh is None else round(oh, 2), "over": om, "road_m": round(road, 1), "face_deg": round(ang)}
        rows.append(row)
        if gap is None:
            faults["nothing below"].append(n)
        else:
            if gap > FLOAT_M:
                faults["floating"].append(n)
            if gap < -SINK_M:
                faults["sunk"].append(n)
            if kind_of(bm) != "seat":
                faults["not on a seat: " + kind_of(bm)].append(n)
        if road < ROAD_M:
            faults["on or by the road"].append(n)
        if oh is not None and oh < INSIDE_M + HIP_M + 0.9 and kind_of(om) != "seat":
            faults["inside something"].append(n)
        if ang > FACE_DEG:
            faults["facing away"].append(n)
    summ = {"members": len(rows), "by_layer": dict(Counter(L)),
            "faults": {k: {"n": len(v), "s": sorted({rows[j]["s"] for j in v})[:40],
                           "below": dict(Counter(rows[j]["below"] for j in v).most_common(6))} for k, v in faults.items()},
            "gap_m": {"p1": float(np.nanpercentile([r["gap_m"] for r in rows if r["gap_m"] is not None], 1)),
                      "median": float(np.nanmedian([r["gap_m"] for r in rows if r["gap_m"] is not None])),
                      "p99": float(np.nanpercentile([r["gap_m"] for r in rows if r["gap_m"] is not None], 99))},
            "below_materials": dict(Counter(r["below"] for r in rows).most_common(12))}
    Path(out).write_text(json.dumps({"summary": summ, "rows": rows}, indent=0))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
