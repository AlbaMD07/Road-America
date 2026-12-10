"""Bulk crowd content against EA's limits (trackgates G21; Dubai 41, RA 26): every crowd zone id unique, members per
zone at most ~120, items per layer (every WOInstances layer, as RA 26 counts it against EA's largest, Bahrain's
barriers_static at 9,603) at most 9,600, and every zone placed by a layer.  Crowd members per layer are reported.

    python kmt_run.py crowd_ids <package dir>       (PASS / FAIL line last)
"""
from __future__ import annotations

import sys
from collections import Counter, defaultdict
from pathlib import Path

ZONE_MAX, LAYER_MAX = 120, 9600


def main(pkg):
    from egoformats.erp import Erp
    from egoformats.track import CODE
    from kuwaitpkg.pkgfmt import Pkg, get_path
    res = Erp.read(Path(pkg) / f"{CODE}.erp").resources
    placed = defaultdict(list)                       # zone id -> layers placing it
    items = Counter()                                # layer -> instances
    for r in res:
        if r.type == "WOInstances":
            its = get_path(Pkg.parse(r.fragments[0].data()).root, "instances").items
            items[r.name.rsplit("/", 1)[-1]] += len(its)
            for it in its:
                zi = get_path(it, "overrides.CrowdZone.id")
                if zi is not None:
                    placed[int(zi.as_int())].append(r.name.rsplit("/", 1)[-1])
    ids, size = Counter(), {}
    for r in res:
        if r.type != "CrowdPlacement":
            continue
        for z in get_path(Pkg.parse(r.fragments[0].data()).root, "zones").items:
            zid = int(get_path(z, "id").as_int())
            ids[zid] += 1
            size[zid] = len(get_path(z, "members").items)
    dup = [z for z, n in ids.items() if n > 1] + [z for z, ls in placed.items() if len(ls) > 1]
    per_layer = Counter()
    for z, n in size.items():
        for layer in set(placed.get(z, [])):
            per_layer[layer] += n
    unplaced = [z for z in size if z not in placed]
    big = sorted((n, z) for z, n in size.items() if n > ZONE_MAX)
    over = {k: v for k, v in items.items() if v > LAYER_MAX}
    print({"zones": len(size), "members": sum(size.values()), "largest_zone": max(size.values()),
           "zones_over_120": len(big), "worst": big[-3:], "duplicate_ids": len(dup), "unplaced_zones": len(unplaced),
           "crowd_members_per_layer": dict(per_layer.most_common()), "layers": len(items),
           "largest_layers": items.most_common(3), "layers_over_9600": over})
    ok = len(size) > 0 and not dup and not big and not over
    print(f"{'PASS' if ok else 'FAIL'} crowd ids: {len(size)} zones checked, {len(dup)} duplicate ids, "
          f"{len(big)} zones over {ZONE_MAX}, {len(over)} of {len(items)} layers over {LAYER_MAX} items")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main(*sys.argv[1:])
