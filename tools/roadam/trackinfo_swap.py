"""Swap one resource, the track-info height field, into a finished package (R10, Watkins Glen lesson 27; trackgates G3).

R1-R9 stored the camtrack height field's tile 0 at grid cell (0, 4); EA's Bahrain and Autopolis store it at (0, 0) (an
empty tile where no data falls) and Watkins Glen's W2, at (0, 2), crashed the game on loading.  kmt_run.py's
camtrack.trackinfo hook now writes (0, 0) first; this puts the regenerated file into a built package without a
rebuild, and checks that it is the only resource that changes.

    python trackinfo_swap.py <package dir> <camtrack trackinfo out dir> <out package dir>       (kmt_run: CODE)
"""
from __future__ import annotations

import hashlib
import shutil
import sys
from pathlib import Path


def main(pkg, ti, out):
    from egoformats.erp import Erp, Resource
    from egoformats.track import CODE
    pkg, ti, out = Path(pkg), Path(ti), Path(out)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(pkg, out, ignore=shutil.ignore_patterns("*.erp"))
    e = Erp.read(pkg / f"{CODE}.erp")
    res = list(e.resources)
    name = f"eaid://environment_package/tracks/{CODE}/tod/trackinfo_{CODE}.trackinfobin"
    i = next(i for i, r in enumerate(res) if r.name == name)
    new = (ti / "resources" / f"trackinfo_{CODE}.trackinfobin.temp0.bin").read_bytes()
    old = res[i].fragments[0].data()
    res[i] = Resource.like(name, res[i], [new])
    o = Erp(e.version)
    o.resources = res
    o.write(out / f"{CODE}.erp")
    # only that resource differs
    a = {r.name: hashlib.sha256(b"".join(f.data() for f in r.fragments)).hexdigest() for r in e.resources}
    b = {r.name: hashlib.sha256(b"".join(f.data() for f in r.fragments)).hexdigest()
         for r in Erp.read(out / f"{CODE}.erp").resources}
    diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
    print({"swapped": name, "bytes_before": len(old), "bytes_after": len(new), "resources": len(b),
           "resources_changed": diff})
    if diff != [name]:
        raise SystemExit(f"more than the track info changed: {diff}")


if __name__ == "__main__":
    main(*sys.argv[1:])
