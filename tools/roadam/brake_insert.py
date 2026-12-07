"""A brake line inserted where a corner needs a second one (Kyalami's way: in-between ids), its race-AI speed scaled.

    python kmt_run.py brake_insert <pkg dir> <gamedata> <out pkg dir> <new id>:<after id>:<lap m>:<factor>[:<settings id>] ...

0.45 (the user, 19 Nov: "some of the AI tend to have problems around turn 8-9-10"; the 0.43 race, work/audit/rec_1118):
2 of 80 AI laps ran 4-9 m off on the exit of T8's fast second arc (s 2,420 R; no car within 30 m), the pack 244-256
km/h there, 13-15 km/h faster than the user, 2.5 m from the line.  In a race the AI takes its corner speeds from the
brake lines (Dubai lesson 64), each team's curvature_modifiers scaling the speed it allows for the line's curvature;
T8 has one line (id 70, its first apex, s 1,990) and none on the second arc.  The new line goes on the main route's gate
nearest <lap m>; in every team's brakelinesettings (slicks and wets) it is a copy of <after id>'s settings with every
curvature modifier times <factor> (kept inside EA's 0.81-1.50), placed after it.  Records, gates, routes unchanged.
Road America R4 (lesson 28): <settings id>, when given, is the line whose settings are copied instead of <after id>'s
(the line before the Carousel is T7's, curvature 1.19: copied, it would allow the AI more speed, not less).
"""
from __future__ import annotations

import copy
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from egoformats import bxml
from egoformats.erp import Erp
from egoformats.track import CODE
from kuwaitpkg import aigen as A

EA_RANGE = (0.81, 1.50)


def centreline(gd: Path):
    import csv
    r = list(csv.DictReader(open(gd / "centerline.csv")))
    return np.array([float(x["s_m"]) for x in r]), np.array([[float(x["x"]), -float(x["y"])] for x in r])


def main(pkg, gd, out, *specs):
    pkg, gd, out = Path(pkg), Path(gd), Path(out)
    S, C = centreline(gd)
    tc = cKDTree(C)
    e = Erp.read(pkg / f"{CODE}.erp")
    res = e.resources
    si = next(i for i, r in enumerate(res) if r.type == "AISplineData")
    doc = bxml.parse(res[si].fragments[0].data())
    sp = A.load_spline(doc)
    main_gates = [g for g in sp.pos if g < 900]
    lap = {g: float(S[tc.query(sp.pos[g][[0, 2]])[1]]) for g in main_gates}
    have = {b for b, _ in sp.brake}
    plan, rep = [], {"lines": {}}
    bl_root = doc.root.find("brake_lines")
    for spec in specs:
        parts = spec.split(":")
        nid, after, m, f = int(parts[0]), int(parts[1]), float(parts[2]), float(parts[3])
        srcid = int(parts[4]) if len(parts) > 4 else after
        if nid in have:
            raise SystemExit(f"brake line {nid} exists already")
        if after not in have or srcid not in have:
            raise SystemExit(f"no brake line {after} / {srcid} to copy")
        g = min(sp.main.gates, key=lambda q: abs(lap[q] - m))
        els = list(bl_root.elements())
        k = next(i for i, x in enumerate(els) if int(x.get("id")) == after)
        new = copy.deepcopy(els[k])
        new.set("id", str(nid))
        new.set("gate_id", str(g))
        bl_root.children.insert(bl_root.children.index(els[k]) + 1, new)
        plan.append((nid, after, f, srcid))
        have.add(nid)                                  # a later spec may go after this one
        rep["lines"][str(nid)] = {"gate": g, "lap_m": round(lap[g]), "after": after, "settings_of": srcid, "factor": f}
    # R4 (lesson 28): the spline's count follows the lines (it stayed at the old count), and every new line gets a
    # corner of its own round it (4 gates before, 2 after, never into an existing corner; EA holds one brake line in
    # each corner zone); the existing corners are kept as they are and every corner renumbered in lap order (pit
    # corners last; pair_id names gates, so it holds)
    bl_root.set(A._count_key(bl_root), str(len(list(bl_root.elements()))))
    if plan:
        mg = sp.main.gates
        idx = {g: i for i, g in enumerate(mg)}
        cs, ce = doc.root.find("corner_start_lines"), doc.root.find("corner_end_lines")
        ends = {x.get("id"): x for x in ce.elements()}
        track, pitc = [], []
        for x in cs.elements():
            (track if int(x.get("gate_id")) in idx and int(ends[x.get("id")].get("gate_id")) in idx else pitc).append(
                (x, ends[x.get("id")]))
        spans = [(idx[int(x.get("gate_id"))], idx[int(y.get("gate_id"))]) for x, y in track]
        for nid, *_rest in plan:
            j = idx[rep["lines"][str(nid)]["gate"]]
            s0, e0 = j - 4, j + 2
            for a0, b0 in spans:                       # never into an existing corner: shrink to fit
                if a0 <= j <= b0:
                    raise SystemExit(f"brake line {nid} falls inside an existing corner ({mg[a0]}..{mg[b0]})")
                if b0 < j and b0 >= s0:
                    s0 = b0 + 1
                if a0 > j and a0 <= e0:
                    e0 = a0 - 1
            spans.append((s0, e0))
            track.append((bxml.Node("corner_start_line", [("id", "-1"), ("gate_id", str(mg[s0]))], []),
                          bxml.Node("corner_end_line", [("id", "-1"), ("gate_id", str(mg[e0]))], [])))
            rep["lines"][str(nid)]["corner_gates"] = [mg[s0], mg[e0]]
        track.sort(key=lambda t: idx[int(t[0].get("gate_id"))])
        allc = track + pitc
        for k, (x, y) in enumerate(allc):
            x.set("id", str(k)); y.set("id", str(k))
        cs.children = [x for x, _ in allc]
        ce.children = [y for _, y in allc]
        cs.set(A._count_key(cs), str(len(allc)))
        ce.set(A._count_key(ce), str(len(allc)))
        sp2 = A.load_spline(doc)
        mc = [(idx[int(x.get("gate_id"))], idx[int(y.get("gate_id"))]) for x, y in track]
        for nid, *_rest in plan:                       # each new line in exactly one corner (EA)
            g = rep["lines"][str(nid)]["gate"]
            assert sum(1 for s0, e0 in mc if s0 <= idx[g] <= e0) == 1, nid
        rep["corners"] = [(mg[s0], mg[e0]) for s0, e0 in sorted(mc)]
        rep["num_brake_lines"] = doc.root.find("brake_lines").get(A._count_key(doc.root.find("brake_lines")))
    res[si] = A.replace_data(res[si], [bxml.encode_stream(doc), bxml.string_stats(doc)])
    n = 0
    for i, r in enumerate(res):
        if r.type != "AIBrakeSettings":
            continue
        d = bxml.parse(r.fragments[0].data())
        for ts in d.root.elements():
            lines = list(ts.elements("brake_line"))
            if not lines:
                continue
            for nid, after, f, srcid in plan:
                at = next((x for x in lines if int(x.get("id")) == after), None)
                src = next((x for x in lines if int(x.get("id")) == srcid), None)
                if at is None or src is None:
                    raise SystemExit(f"{r.name}: brake line {after} / {srcid} has no settings")
                new = copy.deepcopy(src)
                new.set("id", str(nid))
                for grp in new.elements("curvature_modifiers"):
                    for row in grp.elements():
                        row.set("modifier", f"{float(np.clip(float(row.get('modifier')) * f, *EA_RANGE)):.6f}")
                ts.children.insert(ts.children.index(at) + 1, new)
                lines = list(ts.elements("brake_line"))
        res[i] = A.replace_data(r, [bxml.encode_stream(d), bxml.string_stats(d)])
        n += 1
    rep["brake_settings_resources"] = n
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(pkg, out, ignore=shutil.ignore_patterns("*.erp"))
    e.write(out / f"{CODE}.erp")
    (out.parent / "brake_insert.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep))


if __name__ == "__main__":
    main(*sys.argv[1:])
