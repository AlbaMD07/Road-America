"""LilSki's pit wall for trackgen's `pit.wall_follow_csv` (copied from MotorLand-Aragon
tools/roadam/visual/pit_wall_follow_ac.py, adapted).

    python tools/roadam/pit_wall_follow_ac.py <ra_ac dir> <pit_lane.csv> <out.csv>

Road America's pit wall in lilski_road_america.kn5 is the node VISWALL.074 (material WALLS, with the signs on it as
_SUB1/_SUB2) and the armco on top of it (armco.PIT.001), on the track side of the pit lane: in KMT's
pit_wall_follow frame that is side -1 (the physics road 01ROAD.013 is on -1, the paddock on +1).  Measured
(tools/roadam: pitmats survey): lane face 3.4-3.8 m from the AC pit AI line, pit s 528-1,128; the physics wall
01WALL.075 agrees (3.5 m).  The face is read in KMT's bins (2 m), 0.2-1.5 m above the line, 2-8 m out.
"""
import csv
import os
import sys
from pathlib import Path

import numpy as np

KMT = os.environ.get("KMT", "/home/user/work/kmt")
sys.path[:0] = [KMT + "/tools/trackgen/kuwait", KMT + "/tools/acformats"]
import pit_wall_follow as PF  # noqa: E402

PF.SEARCH_M = (2.0, 8.0)
PF.MIN_H_M, PF.MAX_H_M = -0.3, 1.5
SIDE = -1.0
NODES = ("VISWALL.074", "armco.PIT")


def main(argv):
    from acformats import kn5
    ra, pit_csv, out = Path(argv[1]), Path(argv[2]), Path(argv[3])
    k = kn5.read(str(ra / "lilski_road_america.kn5"), load_textures=False)
    V = np.concatenate([n.verts["pos"].astype(float) for n, _ in k.world_meshes()
                        if n.verts is not None and n.name.startswith(NODES)])
    rows = list(csv.DictReader(open(pit_csv)))
    if "s_pit_m" not in rows[0]:
        P = np.array([[float(r["x"]), float(r["y"])] for r in rows])
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        for r, v in zip(rows, s):
            r["s_pit_m"] = v
    sb, face = PF.profile(V, rows, SIDE)
    rr = PF.runs(sb, face)
    with open(out, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["s_pit_m", "face_m", "run"])
        for i, (s, f) in enumerate(rr):
            for x, y in zip(s, f):
                w.writerow([f"{x:.2f}", f"{y:.3f}", i])
    for i, (s, f) in enumerate(rr):
        print(f"run {i}: pit s {s[0]:.0f}-{s[-1]:.0f}, face {f.min():.2f}-{f.max():.2f} m (median {np.median(f):.2f})")
    return 0 if rr else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
