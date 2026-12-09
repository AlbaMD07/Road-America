"""R9: EA's seated pit-wall engineers, one per team stand in each mode, as on EA's Bahrain (pit-lane audit, 9 Dec 2026;
Brno lesson 41, Dubai 130; the user, 9 Dec: "Proceed with your plan").

R8 had one shared `animatedcharacters` layer in every mode's world: 12 engineers at the 12 boxes, so in the 2025 and
story modes (10 stands) two sat where there is no stand.  Brno's rule (tools/brno/b15/pitwall_crew.py): a new layer
`animatedcharacters_<mode>` per garage layer, with one Bahrain PitWallCharacter (its mode's) per stand of that layer,
placed relative to its stand as Bahrain's same-team engineer is to its own (M = M_char @ inv(M_stand_bahrain) @
M_stand_ra; at Bahrain that is the stand's own transform); each world loads its garage layer's crew instead of the
shared layer, which is removed.

The stands and pit-board crew are not moved (lesson 35): the audit's "six stands 0.2-0.35 m in the wall" compared every
stand with the wall's median distance from pit_1, but pit_1 is not parallel to the wall (5.7 m from its lane face at the
first box, 6.6 m past the last).  Against the wall where each stand is, every back is 0.31-0.67 m clear of it (Bahrain:
0.2 m and more).  The wall's face is still fitted from its pieces' meshes and each engineer's distance from it reported.
    python pitwall_ra.py <package dir> [report json]      (in place; through kmt_run)"""
import copy, json, re, sys
from pathlib import Path
import numpy as np

BWEP = "/home/user/dl/game/x/Dubai_game_files/batch1/2025_asset_groups/environment_package/tracks/bahrain/wep"
WALL_LANE_H = (0.05, 1.2)  # the wall pieces' lane face is taken over a car's height above pit_1
BAHRAIN_MODE = {"f1_story": "f1_previous_story", "f1_previous_myteam": "f1_myteam"}


def team(n):
    n = re.sub(r"^pit_perch_(current|next|previous|invite|f\d+_story)_", "", n)
    return re.sub(r"_stage\d+.*$", "", n).rstrip("0123456789_")


def main(pkg, rep_path=None):
    from egoformats.erp import Erp, Resource
    from egoformats import bxml
    from egoformats.track import CODE
    import kuwaitpkg.ambience as AM
    from kuwaitpkg.aigen import ts_knots
    from kuwaitpkg.assemble import pkg_bytes_fresh
    from kuwaitpkg.layers import uid_bytes
    from kuwaitpkg.pkgfmt import Pkg, Val, get_path
    from scipy.spatial import cKDTree

    items = lambda r: get_path(Pkg.parse(r.fragments[0].data()).root, "instances").items
    name = lambda it: str(get_path(it, "name").value).split("$")[-1]
    p = Path(pkg) / f"{CODE}.erp"
    e = Erp.read(p)
    res = e.resources
    K = ts_knots(bxml.parse(next(r for r in res if r.name.endswith("_ai_track.trackspacespline")).fragments[0].data()))
    pit = np.array(K["pit_1"])[:, [0, 2]]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pit, axis=0), axis=1))]
    t = np.gradient(pit, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)
    nl = np.c_[-t[:, 1], t[:, 0]]
    tree = cKDTree(pit)

    def lat0(q, N):
        i = tree.query(q)[1]
        return i, float((q - pit[i]) @ N[i])
    garage_layers = [r for r in res if r.type == "WOInstances" and re.search(r"-objects_garages_[a-z0-9_]+\.layer$", r.name)]
    side = np.sign(np.median([lat0(AM._mat(it)[3, [0, 2]], nl)[1] for r in garage_layers for it in items(r)
                              if name(it).startswith("pit_perch_")]))
    trk = nl * side                                                    # unit normal towards the pit wall / track

    # the wall pieces' lane face along the boxes: per 5 m of pit_1, the nearest piece vertex at a car's height; a straight
    # line fitted to it (the wall is straight; pit_1 is not parallel to it: 5.7 m from it at the first box, 6.4 m at the last)
    import sys as _s
    from kuwaitpkg import dressing as D
    _s.path.insert(0, str(Path(__file__).resolve().parents[3] / "vendor/kuwait-f1-mod/tools/render"))
    from kmtrender.scene import Models

    class Merged:
        resources = res
    Mods = Models(Merged)
    y3 = np.array(K["pit_1"])[:, 1]
    box = [s[lat0(AM._mat(it)[3, [0, 2]], trk)[0]] for r in garage_layers for it in items(r) if name(it).startswith("pit_perch_")]
    s0, s1 = min(box) - 10, max(box) + 10
    sv, lv = [], []
    for r in res:
        if r.type == "WOInstances" and r.name.endswith("-barriers_static.layer"):
            for it in items(r):
                if not name(it).startswith("ea_pitwall"):
                    continue
                parts = Mods.parts(D.item_model(it))
                if not parts:
                    continue
                P = np.concatenate([q[0].reshape(-1, 3) for q in parts])
                Pw = (np.c_[P, np.ones(len(P))] @ D.item_matrix(it))[:, :3]
                ii = tree.query(Pw[:, [0, 2]])[1]
                la = ((Pw[:, [0, 2]] - pit[ii]) * trk[ii]).sum(1); h = Pw[:, 1] - y3[ii]
                m = (s[ii] >= s0) & (s[ii] <= s1) & (la > 3) & (la < 9) & (h > WALL_LANE_H[0]) & (h < WALL_LANE_H[1])
                sv += list(s[ii][m]); lv += list(la[m])
    sv, lv = np.array(sv), np.array(lv)
    bins = np.arange(s0, s1, 5.0)
    fs = [(b + 2.5, lv[(sv >= b) & (sv < b + 5)].min()) for b in bins if ((sv >= b) & (sv < b + 5)).sum()]
    fs = np.array(fs)
    fit = np.polyfit(fs[:, 0], fs[:, 1], 1)
    resid = fs[:, 1] - np.polyval(fit, fs[:, 0])
    # the pieces are long boxes: their vertices fall in about every other 5 m bin; the fit must span the boxes and hold
    assert len(fs) >= 10 and fs[0, 0] < s0 + 15 and fs[-1, 0] > s1 - 15 and np.abs(resid).max() < 0.25, (fs, np.abs(resid).max())
    face = lambda ss: float(np.polyval(fit, ss))


    # 2. engineers: one per stand, per garage layer, as Bahrain seats them
    garage_layers = [r for r in res if r.type == "WOInstances" and re.search(r"-objects_garages_[a-z0-9_]+\.layer$", r.name)]
    shared = next(r for r in res if r.name.endswith("-animatedcharacters.layer"))
    T = shared.name.rsplit("-", 1)[0] + "-"
    rep, new, loads = {}, [], {}
    for g in garage_layers:
        mode = g.name.rsplit("-objects_garages_", 1)[1].removesuffix(".layer")
        bm = BAHRAIN_MODE.get(mode, mode)
        be = Erp.read(Path(BWEP) / f"bahrain_{bm}.erp").resources
        bst = {name(it): AM._mat(it) for it in items(next(r for r in be if r.name.endswith(f"-objects_garages_{bm}.layer")))
               if name(it).startswith("pit_perch_")}
        kst = [(name(it), AM._mat(it)) for it in items(g) if name(it).startswith("pit_perch_")]
        br = next(r for r in be if r.name.endswith("-animatedcharacters.layer"))
        pk = Pkg.parse(br.fragments[0].data())
        lay = f"animatedcharacters_{mode}"
        pk.root.get("layer").value = lay
        ins = get_path(pk.root, "instances")
        pairs, extra = {}, []
        for it in ins.items:
            M = AM._mat(it)
            bk = min(bst, key=lambda b: np.linalg.norm(bst[b][3, [0, 2]] - M[3, [0, 2]]))
            gap = float(np.linalg.norm(bst[bk][3, [0, 2]] - M[3, [0, 2]]))
            if gap < 0.5:
                pairs.setdefault(team(bk), (it, M @ np.linalg.inv(bst[bk])))
            else:
                extra.append({"name": name(it), "nearest_stand_m": round(gap, 1)})
        any_pair = next(iter(pairs.values()))
        keep, rows = [], []
        for k, (sn, Ms) in enumerate(kst):
            src_it, rel = pairs.get(team(sn), any_pair)
            it2 = copy.deepcopy(src_it)
            nm = f"{lay}$PitWallCharacter_{k}"
            get_path(it2, "name").value = nm
            it2.set("uniqueid", Val.woid(uid_bytes(CODE, nm)))
            Mc = rel @ Ms
            AM._set_mat(it2, Mc)
            keep.append(it2)
            rows.append({"name": f"PitWallCharacter_{k}", "stand": sn, "team_matched": team(sn) in pairs,
                         "rel_offset_m": round(float(np.linalg.norm(rel[3, :3])), 3),
                         "lat": round(lat0(Mc[3, [0, 2]], trk)[1], 2), "s": round(float(s[lat0(Mc[3, [0, 2]], trk)[0]]), 1),
                         "from_wall_m": round(face(s[lat0(Mc[3, [0, 2]], trk)[0]]) - lat0(Mc[3, [0, 2]], trk)[1], 2)})
        ins.items[:] = keep
        rn = T + f"{lay}.layer"
        assert not any(r.name == rn for r in res), rn
        new.append(Resource.like(rn, shared, [pkg_bytes_fresh(pk)]))
        loads[g.name] = rn
        rep[mode] = {"bahrain_mode": bm, "placed": len(rows), "stands": len(kst),
                     "team_matched": sum(r["team_matched"] for r in rows), "bahrain_on_no_stand": extra, "rows": rows}
    at = res.index(shared)
    res[at:at + 1] = new                                              # the shared layer goes; the per-mode ones take its place
    added = {}
    for i, r in enumerate(res):
        if r.type != "World":
            continue
        w = Pkg.parse(r.fragments[0].data())
        L = w.root.get("layers")
        names = [str(v.value) for v in L.items]
        if shared.name not in names:
            continue
        add = [loads[gn] for gn in names if gn in loads]
        assert len(add) == 1, (r.name, add)
        L.items[:] = [v for v in L.items if str(v.value) != shared.name] + [Val.str(add[0])]
        res[i] = Resource.like(r.name, r, [pkg_bytes_fresh(w)] + [f.data() for f in r.fragments[1:]])
        added[r.name.rsplit("/", 1)[-1]] = add[0].rsplit("-", 1)[-1]
    assert len(added) == 11, added
    e.write(p)
    chk = Erp.read(p).resources
    assert not any(r.name == shared.name for r in chk) and all(any(r.name == rn for r in chk) for rn in loads.values())
    fw = [r["from_wall_m"] for v in rep.values() for r in v["rows"]]
    assert min(fw) > 0.3, min(fw)                                     # every engineer in front of the wall
    out = {"engineer_from_wall_m": [min(fw), max(fw)], "wall_face_m": {"at_s": [round(s0, 1), round(s1, 1)], "lat": [round(face(s0), 2), round(face(s1), 2)],
                           "fit_resid_max_m": round(float(np.abs(resid).max()), 3)},
           "engineers": {m: {k: v[k] for k in ("bahrain_mode", "placed", "stands", "team_matched")} for m, v in rep.items()},
           "worlds": added}
    print(json.dumps(out, indent=1))
    if rep_path:
        Path(rep_path).write_text(json.dumps({**out, "modes": rep}, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
