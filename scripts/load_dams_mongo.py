import glob, json
from datetime import datetime
from pymongo import MongoClient

col = MongoClient("mongodb://localhost:27017")["water_mongo"]["dams"]
col.drop()

def d(s):
    return datetime.strptime(s, "%Y-%m-%d")

def g(lst, i):
    return lst[i] if lst and i < len(lst) else None

docs = []
for f in sorted(glob.glob("1_raw/dams_json/dams/*.json")):
    j = json.load(open(f, encoding="utf-8"))
    m, s, s2 = j.get("meta", {}), j.get("series", {}), j.get("s2", {})
    obs = []
    for i, day in enumerate(s.get("dates", [])):
        vol, fill = g(s.get("volume_mcm"), i), g(s.get("fill_pct"), i)
        if vol is not None or fill is not None:
            obs.append({"date": d(day), "volume_mcm": vol, "fill_pct": fill,
                        "source": g(s.get("source"), i)})
    sat = [{"date": d(day), "area_km2": g(s2.get("area_km2"), i),
            "volume_est_mcm": g(s2.get("volume_est_mcm"), i)}
           for i, day in enumerate(s2.get("dates", []))]
    docs.append({
        "_id": j["id"], "name": m.get("name"), "basin_id": m.get("basin_id"),
        "location": {"lat": m.get("lat"), "lon": m.get("lon")},
        "river": m.get("river"), "year_built": m.get("year_built"),
        "capacity_mcm": m.get("capacity_mcm"), "purpose": m.get("purpose"),
        "last_observation": {
            "date": d(m["obs_date"]) if m.get("obs_date") else None,
            "fill_pct": m.get("fill_pct"), "volume_mcm": m.get("volume_mcm"),
            "source": m.get("source"), "confidence": m.get("confidence")},
        "observations": obs, "satellite_surface": sat})

col.insert_many(docs)
col.create_index("basin_id")
print(col.count_documents({}), "dams;",
      sum(len(x["observations"]) for x in docs), "observations kept")