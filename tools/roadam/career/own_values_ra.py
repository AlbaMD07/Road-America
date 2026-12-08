"""Road America's own value for every Bahrain value the new code still inherits (R7; KMT H98's own_values_ops.py,
adapted: the career audit of 8 Dec 2026 found them cloned from the copy slot).

    . tools/roadam/env.sh && $PY tools/roadam/career/own_values_ra.py <gamedatabases.2025.bin> <ship manifest.json> \
        <out manifest.json> <out own_ops.json>

Reads the stock database (never writes it).  Writes the manifest with these values added to its track_overrides /
overrides (make_swofty.py --db-sets also mirrors every track override as a db.set on tracks.Track[_metadata_=road_america],
the shape KMT shipped on its own new code kuwaitm, H97-H99), and own_ops.json (texts and the trivia steps) that
make_swofty.py appends.  Every choice and its reason goes in the out manifest's sibling own_values_report.json.

  AI tables     the 13 packages R6 left at Bahrain's times (f1_2026_equal_performance, the 2023/2024 and story packages,
                the F1 classics, F2 2022/2023): Bahrain's times x Road America's / Bahrain's per difficulty step, from the
                computed package of the same family (F1 2026 for the 2026 ones, F1 2025 for the older F1 ones and the
                classics, F2 2024 for F2 2022/2023): each table keeps EA's own shape.  Bahrain's 120.0 placeholders
                (pro, classic, safety car) stay.
  Track row     continent Americas (EA's Austin, Miami, Montreal, Mexico, Brazil, Las Vegas), league text of its own,
                trophy as Austin's (the United States GP's), Weather_0.states as EA's majority outside the desert tracks
  per dataset   weekend date 21 June (the late-June daylight R1 set), each race's second fuel settings scaled as the
                first's (sprint feature race, F2 race 2; KMT H98's rule), trophy per dataset as the Track row's
  trivia        seven lines of Road America's own (KMT wrote seven on kuwaitm and they loaded)
  kept          tyre compounds C1/C2/C3, presets and grip 0.963: the AI's race level was set on them (KMT H99: a grip value
                moves the AI more than the player; change one at a time with a race).  TrackVideo track_map/bahrain.bk2:
                no Road America map video exists (Austin's would show another circuit).  statId: Swofty assigns its own.
"""
from __future__ import annotations

import collections
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "vendor/kuwait-f1-mod/tools/egoformats"))
from egoformats.gamedb import GameDb  # noqa: E402

FROM, CODE = "bahrain", "road_america"
KEY = "lng_track_road_america_"
DATE = (21, 6)
STOCK = ["melbourne", "shanghai", "bahrain", "catalunya", "monaco", "montreal", "silverstone", "hungaroring",
         "spa_francorchamps", "monza", "singapore", "suzuka", "abu_dhabi", "texas", "brazil", "austria", "mexico",
         "baku", "zandvoort", "imola", "jeddah", "miami", "las_vegas", "losail", "madrid"]
DESERT = {"bahrain", "abu_dhabi", "jeddah", "losail", "las_vegas"}
TEXT = {
    "league": "A 6.5 km road course in the wooded hills near Elkhart Lake, Wisconsin: long straights, heavy braking "
              "and the fast sweep of the Carousel and the Kink.",
    "trivia_1": "Road America is a 6.5 km road course near Elkhart Lake, Wisconsin, opened in 1955.",
    "trivia_2": "Before the permanent circuit was built, races ran on public roads around Elkhart Lake from 1950 to 1952.",
    "trivia_3": "The lap has 14 turns and rises and falls through the rolling, wooded hills of the Kettle Moraine.",
    "trivia_4": "The Carousel, a long sweeping right-hander, leads onto the Kink, taken nearly flat out.",
    "trivia_5": "Road America hosts IndyCar, IMSA sports cars and NASCAR.",
    "trivia_6": "Road America is one of the longest permanent road courses in North America.",
    "trivia_7": "Wisconsin is known as America's Dairyland.",
}
# package -> the computed package whose Road America / Bahrain ratio it takes
FAMILY = {
    "f1_2026_equal_performance_vehicle_package": "f1_2026_vehicle_package",
    "f1_2025_equal_performance_vehicle_package": "f1_2025_vehicle_package",
    "f1_2025_story_vehicle_package": "f1_2025_vehicle_package",
    "f1_2024_story_vehicle_package": "f1_2025_vehicle_package",
    "f1_2024_vehicle_package": "f1_2025_vehicle_package",
    "f1_2024_beta_vehicle_package": "f1_2025_vehicle_package",
    "f1_2024_equal_performance_vehicle_package": "f1_2025_vehicle_package",
    "f1_2024_world_vehicle_package": "f1_2025_world_vehicle_package",
    "f1_2023_vehicle_package": "f1_2025_vehicle_package",
    "f1_2023_story_vehicle_package": "f1_2025_vehicle_package",
    "f2_2022_story_vehicle_package": "f1_2025_vehicle_package",     # Bahrain's row holds F1 2023 story times here
    "f2_2022_vehicle_package": "f2_2024_vehicle_package",
    "f2_2023_vehicle_package": "f2_2024_vehicle_package",
}
CG = "f1_2025_vehicle_package"    # the F1 classics (f1cg_*): Bahrain's row gives them one table, F1 2023's


def nums(s):
    return [float(x) for x in str(s).replace(" ", "").split(",") if x != ""]


def main(dbp, manp, outp, opsp):
    g = GameDb.read(dbp)
    man = json.loads(Path(manp).read_text())
    act = man["activation"]
    tov = {o["path"]: o for o in act["track_overrides"]}
    rep = {"set": [], "kept": []}
    reg = json.loads((ROOT / "vendor/kuwait-f1-mod/addons/kuwait-career/track_tables.json").read_text())
    row = {c: g.find_row("tracks", "Track", c) for c in STOCK + ["texas"]}
    B = lambda f: g.get(f"{row[FROM]}.{f}")

    def put(path, value, why):
        value = str(value)
        if path in tov:
            tov[path]["value"] = value
        else:
            act["track_overrides"].append({"path": path, "value": value}); tov[path] = act["track_overrides"][-1]
        rep["set"].append(["Track", path, B(path), value, why])

    # ---- AI difficulty tables
    fields = [f for f in reg["track"]["schema"]["fields"] if f.startswith("ai_track_difficulties.") and f.endswith(".time")]
    for f in fields:
        pk = f.split(".")[1]
        if f in tov:
            continue
        b = nums(B(f))
        if not b or b[0] >= 119:
            rep["kept"].append(["Track", f, B(f), "Bahrain's placeholder (no AI pace for this package; EA's 120.0)"]); continue
        ref = FAMILY.get(pk) or (CG if pk.startswith("f1cg_") else None)
        if ref is None:
            raise SystemExit(f"no family for {pk}")
        ra, bh = nums(tov[f"ai_track_difficulties.{ref}.time"]["value"]), nums(B(f"ai_track_difficulties.{ref}.time"))
        v = [x * r / q for x, r, q in zip(b, ra, bh)]
        put(f, ",".join(f"{x:.3f}" for x in v), f"Bahrain's x Road America/Bahrain per step of {ref} (EA's shape kept)")

    # ---- Track row
    cont = collections.Counter(g.get(f"{row[c]}.continent") for c in ("texas", "miami", "montreal", "mexico", "brazil", "las_vegas"))
    put("continent", cont.most_common(1)[0][0], f"EA's North and South American tracks: {dict(cont)}")
    put("league_description", KEY + "league", "Road America's own league text (lang.set)")
    put("trophyType", g.get(f"{row['texas']}.trophyType"), "Austin's (the United States Grand Prix's)")
    st = collections.Counter(g.get(f"{row[c]}.Weather_0.states") for c in STOCK if c not in DESERT and row[c])
    put("Weather_0.states", st.most_common(1)[0][0], f"EA's majority outside the desert tracks {dict(st)} (Bahrain 2)")
    for f, why in (("TrackVideo_0.value", "no Road America map video exists; any stock one shows another circuit"),
                   ("statId", "Swofty assigns the new code's own stat id at activation"),
                   ("Tyres_0.tyre_grip_modifier", "the AI's race level was set on it (KMT H99)")):
        rep["kept"].append(["Track", f, B(f), why])

    # ---- per dataset
    dsets = {}
    for p in g.expand("track_data.game_setup.TrackDataSet_N._metadata_"):
        dsets[g.get(p)] = p[: -len("._metadata_")]
    ov = act["overrides"]
    have = {(d, o["path"]) for o in ov for d in (o.get("datasets") or [])}
    laps = {d: [int(x or 0) for x in o["value"].replace(" ", "").split(",")] for o in ov
            if o["path"].endswith("number_of_laps") for d in (o.get("datasets") or [])}
    burn = {d: float(o["value"]) for o in ov if o["path"].endswith("fuel_burn_per_lap") for d in (o.get("datasets") or [])}
    for ds, dp in dsets.items():
        r = next((q for q in g.rows(dp, "TrackData") if g.get(q + ".track") == FROM), None)
        if r is None:
            continue
        G = lambda f: g.get(f"{r}.{f}")
        vals = {}
        if G("TrackGeneralData_0.weekend_day") not in (None, ""):
            vals["TrackGeneralData_0.weekend_day"] = (str(DATE[0]), "21 June: Road America's late-June daylight (R1)")
        if G("TrackGeneralData_0.weekend_month") not in (None, ""):
            vals["TrackGeneralData_0.weekend_month"] = (str(DATE[1]), "June")
        if G("TrackGeneralData_0.trophyType") not in (None, ""):
            vals["TrackGeneralData_0.trophyType"] = (tov["trophyType"]["value"], "as the Track row's")
        if ds in burn and ds in laps and G("TrackGeneralData_0.fuel_burn_per_lap") not in (None, ""):
            kb = burn[ds] / float(G("TrackGeneralData_0.fuel_burn_per_lap"))
            bl = [int(x or 0) for x in G("TrackGeneralData_0.number_of_laps").replace(" ", "").split(",")]
            i = 1 if len(bl) > 1 and bl[1] and len(laps[ds]) > 1 and laps[ds][1] else 0
            rf = reg["track_data"]["schema"]["tables"]["TrackFuelSettings"]["tables"]["RaceFuelSettings"]["fields"]
            for f in [f"TrackFuelSettings_0.RaceFuelSettings_1.{x}" for x in rf if x != "_metadata_"]:
                x = G(f)
                if x in (None, "") or f.endswith("laps_1") or float(x) == 0:
                    continue
                share = 1.0
                if ".percent_" in f:
                    pc = int(f.rsplit("_", 1)[1]) / 100
                    share = math.ceil(laps[ds][i] * pc) / max(1, math.ceil(bl[i] * pc))
                vals[f] = (f"{float(x) * kb * share:.1f}", f"Bahrain's x burn {kb:.3f} x lap share {share:.3f} (race {i + 1})")
        for f, (v, why) in vals.items():
            if (ds, f) in have or G(f) == v:
                continue
            ov.append({"datasets": [ds], "path": f, "value": v}); rep["set"].append([ds, f, G(f), v, why])
        for f in ("TyreData_0.compound_harder", "TyreData_0.compound_medium", "TyreData_0.compound_softer"):
            if G(f) not in (None, ""):
                rep["kept"].append([ds, f, G(f), "tyres the AI's race level was set on (KMT H99); A/B with a race"])

    # ---- texts and trivia
    ops = [{"op": "lang.set", "language": "*", "key": KEY + k, "value": v} for k, v in TEXT.items()]
    ops += [{"op": "db.set", "select": f"track_trivia.TrackTriviaTrack[track={CODE}]",
             "field": f"TrackTriviaTrivia_{j}.trivia", "value": f"{KEY}trivia_{j + 1}"} for j in range(7)]
    bad = [o for lst in ("overrides", "track_overrides") for o in act[lst] if not isinstance(o["value"], str)]
    if bad:
        raise SystemExit(f"non-string values: {bad[:3]}")
    Path(outp).write_text(json.dumps(man, indent=1) + "\n")
    Path(opsp).write_text(json.dumps({"ops": ops}, indent=1) + "\n")
    Path(outp).with_name("own_values_report.json").write_text(json.dumps(rep, indent=1) + "\n")
    print(f"{len(rep['set'])} values set, {len(ops)} steps, {len(rep['kept'])} kept with a reason")


if __name__ == "__main__":
    main(*sys.argv[1:])
