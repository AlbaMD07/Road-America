"""Pit-lane and paddock views for a render survey (lesson 37 of Road America's R10; WG's render_views_at.py, for the
pit lane): a driver's view every STEP m along the game's pit line, and side views of the lane from both sides (eye
SIDE_M off the line, HIGH_M up, looking at the line) every SIDE_STEP m.
    python pit_views.py <gamedata dir> <out views.json> [step] [side step]"""
import csv, json, sys
import numpy as np

EYE_M, LOOK_M, SIDE_M, HIGH_M = 1.1, 30.0, 22.0, 6.0


def main(gd, out, step="40", side_step="80"):
    rows = list(csv.DictReader(open(f"{gd}/pit_lane.csv", newline="")))
    P = np.array([[float(r["x"]), float(r["z"]), -float(r["y"])] for r in rows])   # game frame: x, up, z
    S = np.array([float(r["s_pit_m"]) for r in rows])
    at = lambda s: np.array([np.interp(s, S, P[:, k]) for k in range(3)])
    vs = []
    for s in np.arange(S[0] + 5, S[-1] - LOOK_M, float(step)):
        e = at(s) + [0, EYE_M, 0]; a = at(s + LOOK_M) + [0, EYE_M * 0.6, 0]
        vs.append({"name": f"pit_{int(s):04d}", "eye": e.tolist(), "at": a.tolist(), "lens": 24.0, "radius": 200.0, "s": float(s)})
    for s in np.arange(S[0] + 20, S[-1] - 10, float(side_step)):
        p = at(s); t = at(s + 2) - at(s - 2); t = t[[0, 2]] / np.linalg.norm(t[[0, 2]]); n = np.array([-t[1], 0, t[0]])
        for tag, sg in (("a", 1), ("b", -1)):
            e = p + n * SIDE_M * sg + [0, HIGH_M, 0]
            vs.append({"name": f"pitside_{int(s):04d}_{tag}", "eye": e.tolist(), "at": (p + [0, 0.5, 0]).tolist(),
                       "lens": 28.0, "radius": 200.0, "s": float(s)})
    json.dump(vs, open(out, "w"), indent=1)
    print(len(vs))


if __name__ == "__main__":
    main(*sys.argv[1:])
