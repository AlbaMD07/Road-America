"""R8: rain blockers over the garages, as EA's Bahrain (career audit, 8 Dec 2026).

Bahrain's vfx layer has 29 rainBlocker_a boxes (vfx_package rainblocker_2x2x1, rendered only to the rain mask: no
look, no collision), two per garage, and two large RainBlocker2x2m over the pit building.  KMT's ambience step drops
them with Bahrain's other vfx placements, so Road America had none and it rained inside the garages in a wet session.
Road America's garage set is placed exactly as Bahrain's relative to each F1Garage (the box at local (3.2, 0, -0.6),
the car spots at (-4.7, 0, -2.9) and (-3.2, 0, 4.6) in both), so Bahrain's own pair, taken in its F1Garage3's frame,
goes on every Road America F1Garage (each vehicles layer's, one pair per distinct garage).  The pit-building boxes are
not copied: Road America's building is LilSki's, not Bahrain's.
    python rain_blockers.py <package dir>      (in place; through kmt_run)"""
import copy, hashlib, sys
from pathlib import Path
import numpy as np

BAH = "/home/user/dl/game/x/Dubai_game_files/batch2/2025_asset_groups/environment_package/tracks/bahrain/wep/bahrain_common.erp"
REF = "F1Garage3"


def main(pkg):
    from egoformats.erp import Erp
    from egoformats.track import CODE
    from kuwaitpkg import aigen as A, dressing as D
    from kuwaitpkg.pkgfmt import Pkg, Val, Obj, Arr, get_path

    def unslot(n):
        if isinstance(n, Val):
            n.slot = None
        elif isinstance(n, Obj):
            for k, v in n.items:
                k.slot = None; unslot(v)
        elif isinstance(n, Arr):
            for v in n.items:
                unslot(v)

    def items(res, suffix):
        out = []
        for r in res:
            if r.type == "WOInstances" and r.name.endswith(suffix):
                out += get_path(Pkg.parse(r.fragments[0].data()).root, "instances").items
        return out
    name = lambda it: str(get_path(it, "name").value).split("$")[-1]
    bres = Erp.read(BAH).resources
    F = next(D.item_matrix(it) for it in items(bres, "-vehicles.layer") if name(it) == REF)
    pos = F[3, [0, 2]]
    blk = sorted((it for it in items(bres, "-vfx.layer") if name(it).startswith("rainBlocker_a")),
                 key=lambda it: np.linalg.norm(D.item_matrix(it)[3, [0, 2]] - pos))[:2]
    rel = [D.item_matrix(it) @ np.linalg.inv(F) for it in blk]       # row vectors: world = local @ M
    p = Path(pkg) / f"{CODE}.erp"; e = Erp.read(p); res = e.resources
    gar, seen = [], []
    for sfx in ("-vehicles.layer", "-vehicles_myteam.layer", "-vehicles_current_myteam.layer"):
        for it in items(res, sfx):
            if name(it).startswith("F1Garage"):
                M = D.item_matrix(it)
                if all(np.linalg.norm(M[3, :3] - q) > 1.0 for q in seen):
                    seen.append(M[3, :3]); gar.append(M)
    i = next(i for i, r in enumerate(res) if r.name.endswith(f"{CODE}-vfx.layer"))
    pk = Pkg.parse(res[i].fragments[0].data()); lst = get_path(pk.root, "instances").items
    if any("rainBlocker" in str(get_path(it, "name").value) for it in lst):
        raise SystemExit("rain blockers already placed")
    n = 0
    for g, Mg in enumerate(gar):
        for k, (R, src) in enumerate(zip(rel, blk)):
            it = copy.deepcopy(src); unslot(it)
            nm = f"vfx$rainBlocker_a_g{g + 1:02d}_{k + 1}"
            it.set("name", Val.str(nm))
            it.set("uniqueid", Val.woid(hashlib.md5(f"{CODE}/{nm}".encode()).digest()))
            get_path(it, "overrides.WorldObject").set("transform", Val.mat4((R @ Mg).reshape(-1).tolist()))
            lst.append(it); n += 1
    res[i] = A.replace_data(res[i], [pk.to_bytes()] + [f.data() for f in res[i].fragments[1:]])
    e.write(p); print(f"{n} rain blockers on {len(gar)} garages")


if __name__ == "__main__":
    main(*sys.argv[1:])
