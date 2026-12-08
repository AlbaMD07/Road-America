"""The track markup EA's tracks carry and Road America didn't (R8; the career audit of 8 Dec 2026: Bahrain 168 elements,
Road America 148).  Dubai's markup_ea.py (lesson 134 there), copied and adapted: Road America already has more pass-by,
whoosh and reverb zones than Bahrain (Aragón's chain), so only the four missing types are added.

Each new element is a copy of Bahrain's element of that type (its attributes and property set), with Road America's
positions (lap fractions on the markup spline) and values.  Corners: tracks/road_america/corners_official.csv (apex,
direction); braking points and corner speeds from Dubai's lapsim (EA's 2026 car tables on the AI line, a human braking).

  visually_impaired_turn_assist  per complex an approach narration (play_turn_narration_<dir>_<slow|medium>, from
        APPROACH_M before braking to braking; slow below SLOW_KMH: the only two speeds Bahrain proves exist), then per
        corner '2 Entrance' (braking -> APEX_M before the apex), '3 Apex' (+-APEX_M), '4 Exit' (EXIT_M); a corner whose
        braking point is closer than MIN_APPROACH_M behind the last one's exit joins its complex (Bahrain's grouping)
  crowd_excitement_zone  the 4 biggest grandstands (crowd zones clustered along the lap), each the lap they overlook
        (+-CROWD_M), crowd_zone = the uniqueid of its central zone
  ai_override       Bahrain limits overtaking in its two twisty sections and turns blocking off through its esses.
        Road America has no esses; its twisty sections are T6-T8 (Hurry Downs, the narrowest part of the lap, where R3's
        AI ran wide) and T12-T13 (Canada Corner to Bill Mitchell Bend): overtaking limited there
  canned_event_wheel_fault  Bahrain's (blowout chance 0.05) over the same share of the lap
  canned_event_wheel_lockup (pit_1)  Bahrain's ('Both') over the LOCKUP_M before the pit limiter line

    python markup_ea.py <package dir> <gamedata> <out package dir> <report json>     (through tools/roadam/audit/run.sh)
"""
import copy, csv, json, os, shutil, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
BAH = os.environ.get("BAHRAIN_COMMON") or ("/home/user/dl/game/x/Dubai_game_files/batch2/2025_asset_groups/"
                                 "environment_package/tracks/bahrain/wep/bahrain_common.erp")
APPROACH_M, APEX_M, EXIT_M, SLOW_KMH = 90.0, 25.0, 12.0, 120.0
MIN_APPROACH_M = 40.0
BRAKE_DROP_KMH = 15.0          # a corner the human brakes or lifts for (lapsim): below this it is taken flat
CROWD_M = 250.0
LOCKUP_M = 130.0               # Bahrain's pit lockup zone: 0.14-0.195 of pit_1, just before its limiter line
NEW = ("visually_impaired_turn_assist", "crowd_excitement_zone", "ai_override", "canned_event_wheel_fault")


def main(pkg, gd, out, rep_f):
    from egoformats import bxml
    from egoformats.erp import Erp
    from egoformats.track import CODE
    from kuwaitpkg import aigen as A, dressing as D
    from kuwaitpkg.pkgfmt import Pkg, get_path, to_jsonable
    pkg, out = Path(pkg), Path(out)
    # the human's speed trace on the AI line (Dubai's lapsim; its own per-turn table is Dubai's and is not used)
    import lapsim
    try:
        lapsim.simulate(pkg, gd, quiet=True, gear_from_recordings=False)
    except Exception as ex:
        print("lapsim's own table skipped:", type(ex).__name__, file=sys.stderr)
    lap, vh = lapsim.LAST["lap"], lapsim.LAST["human"]
    o = np.argsort(lap); lap, vh = np.asarray(lap)[o], np.asarray(vh)[o]
    turns = list(csv.DictReader(open(ROOT / "tracks/road_america/corners_official.csv")))
    e = Erp.read(pkg / f"{CODE}.erp"); res = list(e.resources)
    knots = A.ts_knots(bxml.parse(next(r for r in res if r.type == "TrackSpace").fragments[0].data()))
    km, kp = knots["maintrack"], knots["pit_1"]
    cl = list(csv.DictReader(open(Path(gd) / "centerline.csv")))
    S = np.array([float(r["s_m"]) for r in cl]); Lc = S[-1]
    P = np.array([[float(r["x"]), float(r["z"]), -float(r["y"])] for r in cl])
    Ll = float(lap.max())

    def frac(s):
        i = int(np.argmin(np.abs(S - (s % Lc)))); return A.spline_fraction(km, P[i])
    pitP = np.array(kp); pseg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pitP[:, [0, 2]], axis=0), axis=1))]

    def pfrac(s):
        return float(np.clip(s / pseg[-1], 0, 1))

    def v_at(s):
        return float(np.interp(s % Ll, lap, vh))
    # per turn: braking point (the approach's top speed), minimum speed at the apex (+-25 m)
    brk = {}
    for i, t in enumerate(turns):
        a = float(t["apex_s"]); prev = float(turns[i - 1]["apex_s"])
        near = np.abs(((lap - a + Ll / 2) % Ll) - Ll / 2) <= 25
        before = ((a - lap) % Ll) <= ((a - prev) % Ll)
        vmin = float(vh[near].min())
        w = np.where(before)[0]; w = w[np.argsort((lap[w] - a + Ll / 2) % Ll)]      # the approach in lap order
        j = w[np.where(vh[w] >= vh[w].max() - 0.5)[0][-1]]          # the LAST point at top speed (the sim caps at 280)
        if float(vh[j]) - vmin >= BRAKE_DROP_KMH:
            brk[t["label"]] = {"brake_at": float(lap[j]) if lap[j] <= a else float(lap[j]) - Ll, "min": vmin}
    # Bahrain's prototypes, one per attribute type (and spline)
    btm = bxml.parse(next(r for r in Erp.read(BAH).resources if r.type == "TM").fragments[0].data())

    def atype(m):
        return next((x.get("Type") for x in m.iter() if x.name == "Attribute"), None)
    proto = {}
    for m in btm.root.find("MarkupList").elements():
        proto.setdefault((atype(m), m.get("SplineName")), m)
    i_tm = next(i for i, r in enumerate(res) if r.type == "TM")
    tm = bxml.parse(res[i_tm].fragments[0].data()); ml = tm.root.find("MarkupList")
    have = {atype(m) for m in ml.elements()}
    already = [k for k in NEW if k in have]
    if already:
        raise SystemExit(f"the package already has {already}: run on the package before this stage")
    pit_lockup = [m for m in ml.elements() if atype(m) == "canned_event_wheel_lockup" and m.get("SplineName") == "pit_1"]
    rep = {"added": {}, "turns": {k: {"brake_at": round(v["brake_at"]), "min_kmh": round(v["min"])} for k, v in brk.items()}}

    def add(kind, spline, name, a, b, props, pit=False):
        el = copy.deepcopy(proto[(kind, spline)])
        el.set("Name", name)
        el.set("Start", f"{(pfrac(a) if pit else frac(a)):.5f}"); el.set("End", f"{(pfrac(b) if pit else frac(b)):.5f}")
        for p in el.iter():
            if p.name == "Property" and p.get("Type") in props:
                p.set("Value", str(props[p.get("Type")]))
        ml.children.append(el); rep["added"][kind] = rep["added"].get(kind, 0) + 1
    # 1. visually-impaired turn assist
    n = 0; prev_end = -1e9
    for t in turns:
        apex = float(t["apex_s"]); b = brk.get(t["label"])
        start = b["brake_at"] if b else apex - 60.0
        vmin = b["min"] if b else v_at(apex)
        if start - prev_end >= MIN_APPROACH_M:
            n += 1
            add("visually_impaired_turn_assist", "maintrack", f"corner_assist_{n:02d}", max(start - APPROACH_M, prev_end), start,
                {"turn_assist_trigger": "", "approach_event": f"play_turn_narration_{t['direction']}_{'slow' if vmin < SLOW_KMH else 'medium'}"})
        a = max(start, prev_end)
        for trig, lo, hi in (("2 Entrance", a, apex - APEX_M), ("3 Apex", apex - APEX_M, apex + APEX_M),
                             ("4 Exit", apex + APEX_M, apex + APEX_M + EXIT_M)):
            lo = max(lo, a)
            if hi - lo < 2:
                continue
            n += 1
            add("visually_impaired_turn_assist", "maintrack", f"corner_assist_{n:02d}", lo, hi,
                {"turn_assist_trigger": trig, "approach_event": "play_turn_pre_cue"})
        prev_end = apex + APEX_M + EXIT_M
    # 2. crowd excitement: the 4 biggest grandstands
    from scipy.spatial import cKDTree
    T = cKDTree(P[:, [0, 2]])
    zs = []
    for r in res:
        if r.type != "WOInstances" or not r.name.endswith("-grandstand-crowd.layer"):
            continue
        for it in get_path(Pkg.parse(r.fragments[0].data()).root, "instances").items:
            j = to_jsonable(it)
            if "CrowdZone" not in json.dumps(j.get("overrides", {})):
                continue
            M = D.item_matrix(it); _, i = T.query(M[3, [0, 2]])
            zs.append((S[i], str(j["uniqueid"]).split()[-1]))
    zs.sort()
    if zs:
        cl_, cur = [], [zs[0]]
        for z in zs[1:]:
            if z[0] - cur[-1][0] <= 60:
                cur.append(z)
            else:
                cl_.append(cur); cur = [z]
        cl_.append(cur)
        big = sorted(cl_, key=len, reverse=True)[:4]
        for k, c in enumerate(sorted(big, key=lambda c: c[0][0])):
            mid = c[len(c) // 2]
            add("crowd_excitement_zone", "maintrack", f"crowd_excitement_{k + 1:02d}", c[0][0] - CROWD_M, c[-1][0] + CROWD_M,
                {"crowd_zone": mid[1]})
        rep["crowd_stands"] = [{"s": [round(c[0][0]), round(c[-1][0])], "zones": len(c)} for c in big]
    # 3. AI overrides: overtaking limited in the two twisty sections
    ap = {t["label"]: float(t["apex_s"]) for t in turns}
    add("ai_override", "maintrack", "ai_override_01", ap["T6"] - 80, ap["T8"] + 40, {"block": "Default", "overtake": "Limited"})
    add("ai_override", "maintrack", "ai_override_02", ap["T12"] - 80, ap["T13"] + 40, {"block": "Default", "overtake": "Limited"})
    # 4. tyre fault (Bahrain's share of the lap) and the pit lane's lockup
    add("canned_event_wheel_fault", "maintrack", "faults_and_failures_tyres", 0.7438 * Lc, 0.9086 * Lc, {"chance_blowout": "0.05"})
    if not pit_lockup:
        lim = next(m for m in ml.elements() if atype(m) == "pit_lim_on")
        ls = float(lim.get("Start")) * pseg[-1]
        add("canned_event_wheel_lockup", "pit_1", "lockup_zone_pit", ls - LOCKUP_M, ls, {"race_type": "Both"}, pit=True)
    res[i_tm] = A.replace_data(res[i_tm], [bxml.encode_stream(tm)] + [f.data() for f in res[i_tm].fragments[1:]])
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(pkg, out, ignore=shutil.ignore_patterns("*.erp"))
    oe = Erp(e.version); oe.resources = res; oe.write(out / f"{CODE}.erp")
    Path(rep_f).write_text(json.dumps(rep, indent=1)); print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
