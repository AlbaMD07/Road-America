"""MotorLand Aragón's database and career values, judged against EA's data, as data files for both install routes.

    . tools/roadam/env.sh && $PY tools/roadam/career/aragon_values.py <db copy> <out dir> \
        [--fuel work/data/fuel_ratio.json] [--specialist work/data/specialist.json] [--pitloss work/data/pitloss.json]

Reads (never writes) a copy of the user's gamedatabases.2025.bin, track.json ($TRACK_JSON's ship config,
tracks/road_america/track.json), tracks/road_america/package.json and trackgen's gamedata, and writes into <out dir>:

  manifest_aragon.json   the package manifest's activation values for Aragón (EGO and Swofty: activation applies
                         them to the cloned Bahrain rows); applied by tools/roadam/career/apply_manifest.py
  career.json            the career tables' values for Aragón (Swofty db.set via tools/roadam/make_swofty.py;
                         EGO via tools/roadam/career/ego_career_patch.py, which reads the same file)
  values.json            every value with its source (for the report)

The copy slot is Bahrain (`copy_slot` / `copy_from_track`).  EA's own `texas_nat` rows describe Paul Ricard, so
they are not a reference (LESSONS_COMMUNITY_TRACKS §1 lesson 6 applies to EA's rows *of the same circuit*).
Every value is Bahrain's, overridden where it belongs to the circuit:

  laps          each Bahrain lap count is a race distance class (F1 305 km, sprint 100 km, F2 feature 170 km,
                F2 sprint 120 km; the smallest lap count over it, as every stock track but Monaco/Madrid);
                Aragón's = ceil(distance / 5,345 m)  -> 58 / 19 / 32 / 23
  fuel burn     Bahrain's per dataset x kuwaitpkg.fuel's full-throttle ratio on Aragón's AI spline
                (work/data/fuel_ratio.json, 1.0589), at most EA's highest burn per km in that dataset (lesson 8:
                the model alone would put Aragón above every EA track per km); F1 race loads at most 110 kg
  fuel loads    TrackFuelSettings: Bahrain's x ratio x (our laps / Bahrain's for the race share), as
                kuwaitpkg.fuel.fuel_settings
  sessions      Session Start Times: Bahrain's are evening/night (race 18:45-19:00); Aragón has no floodlights
                (allow_night_start False).  Catalunya's (EA's Spanish daytime) per dataset, else its parent's
  Track row     length 5,345 (official), 17 corners, anticlockwise, Aragón's coordinates, Spain, no night start,
                fuel burn, Catalunya's daylight / career-hub times, weather (Catalunya's sky odds, Alcañiz's
                temperatures), barometric pressure from the altitude
  specialist    work/data/specialist.json (tools/roadam/career/specialist_estimate.py)
  tyre wear     the three scale tables: Bahrain's x 5,412 / lap (tyre life as a distance); lap = trackgen's
                geometry (5,329.2 m: what the car drives; Bahrain's AI spline / official ratio is the same 1.5%)
  pit loss      pitStopTime_Dry/Wet stay Bahrain's (25 / 30 s): Aragón's drive-through loss 17.8 s
                (geometry) against Bahrain's 18.5 s (EA's AI) is within the models' error
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "vendor/kuwait-f1-mod/tools/egoformats"))
from egoformats.gamedb import GameDb, fnv1a64  # noqa: E402

FROM = "bahrain"
SPAIN_SESSIONS = "catalunya"
TRACK = json.loads((ROOT / "tracks/road_america/track.json").read_text())
PKG = json.loads((ROOT / "tracks/road_america/package.json").read_text())
GD = ROOT / "work/ra_v1/gamedata"
L_OFFICIAL = float(PKG["official_length_m"])                      # 5,345
L_GEOM = float(json.loads((GD / "track_data.json").read_text())["length_m"])   # 5,329.2
L_FROM = 5412.0
DIST_CLASSES_KM = (305.0, 100.0, 170.0, 120.0)
ALTITUDE_M = 400.0            # MotorLand's paddock, approx. (uncertain +-50 m): exp(-h / 8,434 m), EA's own fit
# community or dormant rows in the user's database: not EA's own data, left out of every stock spread
NOT_EA = {"melbourne24", "imola_prototype", "imola24", "bahrain24", "portimao", "sochi", "delhi", "hockenheim",
          "autopolis", "nurburgring", "kuwaitc", "sokol", "hanoi", "bahrain_pad", "texas_nat"}
F1_FUEL_CAP_KG = 110.0        # FIA's race fuel limit (2025 rules); EA's own F1 loads stop at 110.0 (9 tracks)
WEAR_TABLES = {"tyre_wear_scale_e1ca72": "e1ca7240ea1ade8e", "tyre_wear_scale_070c09": "070c098aeb9a8c43",
               "tyre_wear_scale_2d566a": "2d566ae4329c1cb5"}
WEAR_FIELDS = ("Harder", "Intermediate", "Medium", "Softer", "Wet")
SESSION_FIELDS = ("p1_start_time", "p2_start_time", "p3_start_time", "q_start_time", "race_start_time",
                  "race2_start_time", "race3_start_time", "ss_start_time")
FUEL_FIELDS = (["Qualifying.full", "Qualifying.one_shot", "Qualifying.short"]
               + [f"RaceFuelSettings_0.laps_{n}" for n in (2, 3, 5, 9, 10, 15, 20)]
               + [f"RaceFuelSettings_0.percent_{p}" for p in (25, 35, 50, 100)])


def laps_for(n_from: int) -> int:
    if n_from == 0:
        return 0
    d = n_from * L_FROM / 1000
    km = min(DIST_CLASSES_KM, key=lambda c: abs(c - d))
    assert math.floor(km * 1000 / L_FROM) + 1 == n_from, (n_from, km)      # Bahrain's own count obeys the rule
    return math.floor(km * 1000 / L_OFFICIAL) + 1


def laps_str(v: str) -> str:
    """'57, 57, 57' -> '58, 58, 58', keeping EA's own spacing."""
    out, i = [], 0
    for part in v.split(","):
        lead = part[: len(part) - len(part.lstrip())]
        out.append(lead + str(laps_for(int(part.strip()))))
    return ",".join(out)


class Db:
    def __init__(self, path):
        self.g = GameDb.read(path)

    def datasets(self):
        g = self.g
        return {g.get(f"track_data.game_setup.TrackDataSet_{i}._metadata_"): f"track_data.game_setup.TrackDataSet_{i}"
                for i in range(g.count("track_data.game_setup", "TrackDataSet"))}

    def td_row(self, ds_path, code):
        for r in self.g.rows(ds_path, "TrackData"):
            if self.g.get(r + ".track") == code or self.g.get(r + "._metadata_") == code:
                return r
        return None

    def table_row(self, base_hex, code):
        base = int(base_hex, 16)
        for n in range(2000):
            rk = fnv1a64(str(n), base)
            i = self.g.index.get(fnv1a64("._metadata_", rk))
            if i is not None and self.g.records[i].value == code:
                return rk
        return None

    def field(self, rk, f):
        i = self.g.index.get(fnv1a64("." + f, rk))
        return None if i is None else self.g.records[i].value


def main(argv) -> int:
    args = [a for a in argv if not a.startswith("--")]
    opt = {argv[i][2:]: argv[i + 1] for i in range(len(argv) - 1) if argv[i].startswith("--")}
    for a in opt.values():
        args.remove(a)
    db, out = Db(args[0]), Path(args[1])
    out.mkdir(parents=True, exist_ok=True)
    fuel = json.loads(Path(opt.get("fuel", ROOT / "work/data/fuel_ratio.json")).read_text())
    spec = json.loads(Path(opt.get("specialist", ROOT / "work/data/specialist.json")).read_text())
    pit = json.loads(Path(opt.get("pitloss", ROOT / "work/data/pitloss.json")).read_text())
    k = float(fuel["ratio"])
    src = {}
    g = db.g
    trow = g.find_row("tracks", "Track", FROM)
    crow = g.find_row("tracks", "Track", SPAIN_SESSIONS)

    def T(f):
        return g.get(f"{trow}.{f}")

    # ---------------------------------------------------------------- Track row
    to = []

    def track(path, value, source):
        to.append({"path": path, "value": str(value)})
        src[f"Track.{path}"] = {"value": str(value), "bahrain": T(path), "source": source}

    track("length_metres", int(L_OFFICIAL), "official GP layout length (FIA); trackgen geometry 5,329.2 m (-0.30%)")
    track("numberOfCorners", int(PKG["corner_count"]), "official 17 turns (tracks/road_america/corners_official.csv)")
    track("direction", "lng_direction_ccw", "anticlockwise (kuwaitpkg schema direction_values)")
    track("latitude", f"{PKG['latitude']:.5f}", "Fenryr's ui_track.json geotags 41 4' 42\" N")
    track("longitude", f"{PKG['longitude']:.5f}", "Fenryr's ui_track.json geotags 0 12' 27\" W")
    track("nationality", PKG["nationality"], "entrants.nationality row 'spain'")
    track("allow_night_start", "False", "no floodlights (Bahrain True)")
    track("PoleOnRight", "False", "grid_slots.csv slot 1 lateral +3.0 m (left of travel), lap.py's rule")
    f1_from = float(T("fuel_burn_per_lap"))
    to.append(None)          # the Track row's burn = the f1 dataset's (set below, after the per-km check)
    src["Track.fuel_burn_per_lap"] = {"bahrain": str(f1_from), "source": "= dataset f1's value"}
    for f in ("Daylight_0.start", "Daylight_0.end", "CareerHubFirstVisit_0.timeofday", "CareerHubLastVisit_0.timeofday"):
        track(f, g.get(f"{crow}.{f}"), "Catalunya's (EA's Spain; 2.5 deg of longitude east: ~10 min earlier sun, left as is)")
    for f in ("clear", "cloudy", "overcast", "light_rain", "heavy_rain"):
        track(f"Weather_0.{f}", g.get(f"{crow}.Weather_0.{f}"), "Catalunya's sky odds (EA's stock value at every "
                                                                "European track: 0.70/0.20/0.10/0/0)")
    track("Weather_0.temperature_min", "17", "Alcañiz summer mean minimum (AEMET normals, approx.; Bahrain 21)")
    track("Weather_0.temperature_max", "31", "Alcañiz summer mean maximum (approx.; Bahrain 32)")
    track("barometricReferencePressure", f"{math.exp(-ALTITUDE_M / 8434):.3f}",
          f"altitude ~{ALTITUDE_M:.0f} m; EA's values follow exp(-h/8,434 m): Mexico 0.775, Austria 0.926, "
          "Interlagos 0.915, Paul Ricard 0.953")
    # Activation keeps the code's existing Track row and only applies these overrides (lesson 6; the user's
    # imola24 row kept Imola's aero_bias and lb_min_time).  texas_nat's row is EA's Paul Ricard, so every
    # field that drives the car, the AI or the strategy is set to the copy slot's (Bahrain's) value here.
    prow = g.find_row("tracks", "Track", TRACK["code"])
    reg = json.loads((ROOT / "vendor/kuwait-f1-mod/addons/kuwait-career/track_tables.json").read_text())
    base_fields = [f for f in reg["track"]["schema"]["fields"]
                   if f.startswith(("ai_track_difficulties.", "ai_track_config.", "track_strategy.",
                                    "weather_strategy.", "ERSSettings."))]
    base_fields += ["tyre_wear", "downForceLevel", "performance_type", "Tyres_0.tyre_grip_modifier"]
    for f in base_fields:
        if T(f) is not None and g.get(f"{prow}.{f}") != T(f):
            to.append({"path": f, "value": T(f)})
            src[f"Track.{f}"] = {"value": T(f), "bahrain": T(f), "texas_nat": g.get(f"{prow}.{f}"),
                                 "source": "Bahrain's (copy slot; the AI, ERS and strategy data are Bahrain's)"}
    for f in ("continent", "aero_bias", "lb_min_time", "trophyType", "TrackVideo_0.value",
              "TrackCrowds_0.defaultAssetGroup", "Weather_0.states", "statId", "track_resource"):
        src[f"Track.{f}"] = {"value": g.get(f"{prow}.{f}"), "bahrain": T(f),
                             "source": "texas_nat's own (kept; see the report)"}

    # ---------------------------------------------------------------- per dataset
    ov = []
    dsets = db.datasets()
    for ds, dp in dsets.items():
        r = db.td_row(dp, FROM)
        if r is None:
            continue
        v = g.get(f"{r}.TrackGeneralData_0.number_of_laps")
        if v not in (None, ""):
            ov.append({"datasets": [ds], "path": "TrackGeneralData_0.number_of_laps", "value": laps_str(v)})
            src[f"{ds}.number_of_laps"] = {"value": ov[-1]["value"], "bahrain": v,
                                           "source": "race distance classes 305/100/170/120 km over 5,345 m"}
        fb = g.get(f"{r}.TrackGeneralData_0.fuel_burn_per_lap")
        k_ds = k
        if fb not in (None, ""):
            # lesson 8: judged per km against EA's own tracks; the model's 6% over Bahrain would make Aragón the
            # heaviest burner per km of every EA track, so the burn stops at EA's highest kg/km for this dataset
            per_km = [float(g.get(f"{q}.TrackGeneralData_0.fuel_burn_per_lap")) /
                      float(g.get(f"{g.find_row('tracks', 'Track', g.get(q + '.track'))}.length_metres")) * 1000
                      for q in g.rows(dp, "TrackData")
                      if g.get(q + ".track") not in NOT_EA and g.get(f"{q}.TrackGeneralData_0.fuel_burn_per_lap")
                      and g.find_row("tracks", "Track", g.get(q + ".track"))
                      and float(g.get(f"{g.find_row('tracks', 'Track', g.get(q + '.track'))}.length_metres") or 0) > 0]
            cap = max(per_km) * L_OFFICIAL / 1000 if per_km else None
            val = float(fb) * k if cap is None else min(float(fb) * k, cap)
            k_ds = val / float(fb)
            ov.append({"datasets": [ds], "path": "TrackGeneralData_0.fuel_burn_per_lap", "value": f"{val:.2f}"})
            src[f"{ds}.fuel_burn_per_lap"] = {
                "value": ov[-1]["value"], "bahrain": fb, "model": f"{float(fb) * k:.2f}",
                "ea_max_kg_per_km": round(max(per_km), 4) if per_km else None,
                "source": f"Bahrain's x {k:.4f} (kuwaitpkg.fuel), at most EA's highest kg/km x 5.345 km"}
        if v not in (None, ""):
            lb, la = int(v.split(",")[0]), laps_for(int(v.split(",")[0]))
            for f in FUEL_FIELDS:
                x = g.get(f"{r}.TrackFuelSettings_0.{f}")
                if x in (None, "") or float(x) == 0:
                    continue
                share = 1.0
                if ".percent_" in f:
                    p = int(f.rsplit("_", 1)[1]) / 100
                    share = math.ceil(la * p) / math.ceil(lb * p)
                y = float(x) * k_ds * share
                if ".percent_" in f and float(x) <= F1_FUEL_CAP_KG < y and not ds.startswith("f2"):
                    y = F1_FUEL_CAP_KG
                ov.append({"datasets": [ds], "path": f"TrackFuelSettings_0.{f}", "value": f"{y:.1f}"})
        # sessions: Catalunya's own row in this dataset, else its parent dataset's (f1 / f2)
        if any(g.get(f"{r}.Session Start Times_0.{f}") not in (None, "") for f in SESSION_FIELDS):
            parent = "f2" if ds.startswith("f2") else "f1"
            for cand in (ds, parent):
                cr = db.td_row(dsets[cand], SPAIN_SESSIONS)
                if cr is not None and any(g.get(f"{cr}.Session Start Times_0.{f}") not in (None, "") for f in SESSION_FIELDS):
                    break
            for f in SESSION_FIELDS:
                if g.get(f"{r}.Session Start Times_0.{f}") in (None, ""):
                    continue
                cv = g.get(f"{cr}.Session Start Times_0.{f}")
                if cv not in (None, ""):
                    ov.append({"datasets": [ds], "path": f"Session Start Times_0.{f}", "value": cv})
            src[f"{ds}.sessions"] = {"value": g.get(f"{cr}.Session Start Times_0.race_start_time"),
                                     "bahrain": g.get(f"{r}.Session Start Times_0.race_start_time"),
                                     "source": f"Catalunya's {cand} row (race start shown)"}
    f1_val = next(o["value"] for o in ov if o["datasets"] == ["f1"] and o["path"].endswith("fuel_burn_per_lap"))
    to[to.index(None)] = {"path": "fuel_burn_per_lap", "value": f1_val}
    src["Track.fuel_burn_per_lap"]["value"] = f1_val
    man = {"_doc": "Aragón's activation values for the package manifest (tools/roadam/career/aragon_values.py; "
                   "applied by tools/roadam/career/apply_manifest.py). Managed paths replace the build's (KMT's) "
                   "values; names (kuwaitpkg.naming / make_swofty.py) and the pit speed limit are left alone.",
           "track_name": TRACK["name"].replace("ó", "o"), "author_name": PKG["author_name"],
           "track_overrides": to, "overrides": ov}

    # ---------------------------------------------------------------- career tables
    career = {"_doc": "Career table values for texas_nat: table path hash -> {field: value} "
                      "(tools/roadam/make_swofty.py db.set; tools/roadam/career/ego_career_patch.py). "
                      "From tools/roadam/career/aragon_values.py; sources in work/data/REPORT.md."}
    # texas_nat already has EA's Paul Ricard row in most career tables, which activation keeps: every flat
    # field that differs from Bahrain's gets Bahrain's (the EGO patch clones whole rows instead).  Tables with
    # sub-tables (replay hero shots, trivia) can't be set field by field: see the report.
    career["_tables"] = {}
    for s in reg["per_track"]:
        if s["schema"].get("tables"):
            continue
        rb, rp = db.table_row(s["base"], FROM), db.table_row(s["base"], TRACK["code"])
        if rb is None:
            continue
        vals = {}
        for f in s["schema"]["fields"]:
            if f in ("_metadata_", "track"):
                continue
            vb = db.field(rb, f)
            if vb is not None and (rp is None or db.field(rp, f) != vb):
                vals[f] = vb
        career["_tables"][s["base"]] = s["id"]
        if vals:
            career[s["base"]] = vals
        src[f"table.{s['id']}"] = {"texas_nat_row": rp is not None, "fields_set_to_bahrain": len(vals)}
    for tid, (top, cor) in ((t, v["aragon"]) for t, v in spec["tables"].items()):
        career[tid] = {"specialistObjectiveMaxSpeed": str(top), "specialistObjectiveAverageCornerSpeed": str(cor)}
        src[f"specialist.{tid}"] = {"value": [top, cor], "bahrain": spec["tables"][tid]["bahrain"],
                                    "source": "specialist_estimate.py: Bahrain's + (Aragón - Bahrain) on one car model"}
    for name, h in WEAR_TABLES.items():
        rk = db.table_row(h, FROM)
        vals = {}
        for f in WEAR_FIELDS:
            v = db.field(rk, f) if rk is not None else None
            if v not in (None, ""):
                vals[f] = str(max(1, round(float(v) * L_FROM / L_GEOM)))
        career[h] = vals
        src[f"wear.{name}"] = {"value": vals, "bahrain": {f: db.field(rk, f) for f in WEAR_FIELDS},
                               "source": f"Bahrain's x {L_FROM:.0f} / {L_GEOM:.1f}"}
    src["pit_loss"] = {"value": "pitStopTime_Dry 25 / Wet 30 (Bahrain's, kept)", "estimate": pit,
                       "source": "tools/roadam/career/pitloss_estimate.py"}
    (out / "manifest_aragon.json").write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    (out / "career.json").write_text(json.dumps(career, indent=1) + "\n")
    (out / "values.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(to)} track overrides, {len(ov)} dataset overrides, {len(career) - 1} career tables -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
