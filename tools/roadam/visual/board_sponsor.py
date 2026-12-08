"""R8: the brake boards at Canada Corner (T12) carried Gulf Air, Bahrain's airline (the donor's sponsor; career audit
8 Dec 2026).  build_all.sh's boards stage now asks for P Zero there; this stage changes a finished package the same way
(the boards' material context sp_<n>_black_sp_gulf_air -> sp_<n>_black_sp_pzero; nothing else moves).
    python board_sponsor.py <package dir> [from=gulf_air] [to=pzero]      (in place; through kmt_run)"""
import sys
from pathlib import Path


def walk(node, f):
    from kuwaitpkg.pkgfmt import Val, Obj, Arr
    if isinstance(node, Obj):
        for i, (k, v) in enumerate(node.items):
            if isinstance(v, Val):
                n = f(v)
                if n is not None:
                    node.items[i] = (k, n)
            else:
                walk(v, f)
    elif isinstance(node, Arr):
        for i, v in enumerate(node.items):
            if isinstance(v, Val):
                n = f(v)
                if n is not None:
                    node.items[i] = n
            else:
                walk(v, f)


def main(pkg, a="gulf_air", b="pzero"):
    from egoformats.erp import Erp
    from egoformats.track import CODE
    from kuwaitpkg import aigen as A
    from kuwaitpkg.pkgfmt import Pkg, Val
    p = Path(pkg) / f"{CODE}.erp"; e = Erp.read(p); n = 0
    for i, r in enumerate(e.resources):
        if r.type != "WOInstances" or not r.name.endswith("-brake_boards.layer"):
            continue
        pk = Pkg.parse(r.fragments[0].data())

        def f(v):
            nonlocal n
            if v.ty == "stri" and f"_sp_{a}" in v.value:
                n += 1; return Val.str(v.value.replace(f"_sp_{a}", f"_sp_{b}"))
        walk(pk.root, f)
        e.resources[i] = A.replace_data(r, [pk.to_bytes()] + [x.data() for x in r.fragments[1:]])
    e.write(p); print(f"{n} references {a} -> {b}")


if __name__ == "__main__":
    main(*sys.argv[1:])
