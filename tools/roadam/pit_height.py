"""The ground beside the pit lane meets the lane (Road America R10, lesson 37; Watkins Glen lessons 37 and 43).

trackgen gives the pit lane the race road's nearest height with almost no fall (`ground_z(drop=0.01, slope=0.005,
cap=0.5)`), and its run-off zones and terrain apron the run-off rule (`ground_z(xy)`: the config's drop and slope from
the road's edge, up to 1.5 m).  Where the lane runs well off the road the two part: on R9 the pit entry's outer edge
(pit s 360-500) stood 0.45-0.86 m over the grass a metre beyond it, a ledge along 140 m of lane (collision and drawn).

Road America's lane itself is smooth (qa/pit_smooth_gate.py: largest bump 0.045 m), so unlike Watkins Glen it keeps
trackgen's heights (`fix` is trackgen's own); only the ground beside it follows it: `fix_off` gives the run-off zones
and the apron within REACH_M of the lane's centre the lane's height there, fading back to their own over FADE_M, and
none of it within KEEP_M of the race road's edge (full by KEEP_M + KEEP_FADE_M), so the road, its kerbs and run-off keep
the heights they were drawn to meet.  `kmt_run.py` routes trackgen's two `zf = lambda xy: self.ground_z(xy)` through it.
"""
from __future__ import annotations

import numpy as np

REACH_M = 12.0               # full effect within this distance of the lane's centre (the lane is 7.5-20 m wide) ...
FADE_M = 10.0                # ... fading to none over the next FADE_M (0.8 m over 10 m: an 8 % bank at the worst)
KEEP_M, KEEP_FADE_M = 2.0, 4.0


def _smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def _profile(b):
    if getattr(b, "_ra_pit_z", None) is not None:
        return b._ra_pit_z
    from scipy.spatial import cKDTree
    c = np.asarray(b.pit["center"], float)
    zo = b.ground_z(c, drop=0.01, slope=0.005, cap=0.5)        # the lane's own height (trackgen's pit surface)
    b._ra_pit_z = (cKDTree(c), zo)
    return b._ra_pit_z


def fix(b, xy, base):
    """The lane's heights: trackgen's own on Road America (kept for WG's call sites)."""
    return base


def fix_off(b, xy, base):
    """trackgen's ground beside the lane (`base` at xy) moved to the lane's height, clear of the race road's edge."""
    if getattr(b, "pit", None) is None:
        return base
    xy = np.asarray(xy, float).reshape(-1, 2)
    base = np.asarray(base, float)
    tree, zo = _profile(b)
    d, i = tree.query(xy)
    k = 1.0 - _smoothstep((d - REACH_M) / FADE_M)
    _, idx = b._tree.query(xy)
    f = b._fr1
    dr = np.einsum("ij,ij->i", xy - f.p[idx, :2], f.n[idx])
    excess = np.maximum(np.where(dr >= 0, dr - b._hl1[idx], -dr - b._hr1[idx]), 0)
    k = k * _smoothstep((excess - KEEP_M) / KEEP_FADE_M)
    return base + k * (zo[i] - base)
