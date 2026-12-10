"""Lint's `scene.stand_back` (KMT H23, H55) on LilSki's stands (R10; trackgates G6, KMT H102).

Lint looks for `trackside_buildings` items whose model is a grandstand; Road America's stands are LilSki's own
models, drawn with his scenery, so lint measures 0 of 0 (every build R1-R10).  Here a stand is found by its seated
crowd (the grandstand-crowd layer, `crowd_audit.py`'s rows): members within LINK_M of each other are one stand.
Each stand faces the nearest part of the lap its crowd watches (the mean direction from its members to their
nearest centreline points), and lint's own test is applied: any lap point behind the stand's back (its members'
rearmost line along that facing) within BACK_VIEW_M, and within the stand's half-width + 60 m sideways.

    python stand_back.py <crowd_audit json> <gamedata dir>      (PASS / WARN line last, with the count measured)
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

BACK_VIEW_M, LINK_M, MIN_MEMBERS = 160.0, 6.0, 20


def main(crowd_json, gd):
    rows = [r for r in json.load(open(crowd_json))["rows"] if r["layer"].startswith("grandstand-crowd")]
    P = np.array([[r["xyz"][0], r["xyz"][2]] for r in rows])
    cl = list(csv.DictReader(open(Path(gd) / "centerline.csv")))
    S = np.array([float(x["s_m"]) for x in cl])
    C = np.array([[float(x["x"]), -float(x["y"])] for x in cl])
    pairs = cKDTree(P).query_pairs(LINK_M, output_type="ndarray")
    from scipy.sparse import coo_matrix
    g = coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(len(P), len(P)))
    n, lab = connected_components(g, directed=False)
    ct = cKDTree(C)
    stands, bad = [], []
    for k in range(n):
        Q = P[lab == k]
        if len(Q) < MIN_MEMBERS:
            continue
        _, i = ct.query(Q)
        to = C[i] - Q
        face = (to / np.linalg.norm(to, axis=1, keepdims=True)).mean(0)
        face /= np.linalg.norm(face)
        along = np.array([-face[1], face[0]])
        u_m = Q @ along
        half = (u_m.max() - u_m.min()) / 2
        c = Q.mean(0)
        back = c + face * ((Q - c) @ face).min()                    # the rearmost row of seats
        rel = C - back
        v = -(rel @ face)
        u = rel @ along
        seen = (v > 0) & (v < BACK_VIEW_M) & (np.abs(u) < half + 60)
        s0 = float(S[ct.query(c)[1]])
        stands.append({"s": round(s0), "members": int(len(Q)), "width_m": round(2 * half), "back_seen": bool(seen.any()),
                       "seen_s": [int(S[seen].min()), int(S[seen].max())] if seen.any() else None,
                       "nearest_behind_m": round(float(v[seen].min()), 1) if seen.any() else None})
        if seen.any():
            bad.append(stands[-1])
    print(json.dumps({"stands": sorted(stands, key=lambda x: x["s"])}, indent=0))
    verdict = "WARN" if bad else "PASS"
    if not stands:
        verdict = "NOT MEASURED"
    print(f"{verdict} stand_back: {len(bad)} of {len(stands)} stands (LilSki's, by their seated crowd) with part of "
          f"the lap within {BACK_VIEW_M:g} m behind them")


if __name__ == "__main__":
    main(*sys.argv[1:])
