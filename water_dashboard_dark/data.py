import os, time
import pandas as pd, requests
from pymongo import MongoClient
from sqlalchemy import create_engine

engine = create_engine(os.environ["DATABASE_URL"])
def sql(q): return pd.read_sql(q, engine)

rain = sql("SELECT * FROM mart.v_basin_month ORDER BY month")
rain["month"] = pd.to_datetime(rain["month"])
levels = sql("SELECT * FROM mart.v_dam_level ORDER BY obs_date")
levels["obs_date"] = pd.to_datetime(levels["obs_date"])
use = sql("SELECT * FROM mart.v_water_use ORDER BY year")
prov = sql("SELECT name, basin_id, lat, lon FROM source.province ORDER BY province_id")
for df, cols in [(rain, ["rain_mm", "normal_mm", "spi_3_months"]),
                 (levels, ["filling_rate_pct", "capacity_mm3"]),
                 (use, ["volume_mm3"]), (prov, ["lat", "lon"])]:
    df[cols] = df[cols].astype(float)
latest = levels.groupby("dam_id").tail(1)

_cache = {"t": 0, "df": None}
def weather():
    """Open-Meteo: rain now and in the next 7 days for every province (kept 15 min)."""
    if time.time() - _cache["t"] < 900:
        return _cache["df"]
    try:
        r = requests.get("https://api.open-meteo.com/v1/forecast", timeout=20, params={
            "latitude": ",".join(map(str, prov.lat)), "longitude": ",".join(map(str, prov.lon)),
            "current": "precipitation", "daily": "precipitation_sum",
            "timezone": "Africa/Casablanca"})
        r.raise_for_status()
        df = prov.copy()
        df["now_mm"] = [x["current"]["precipitation"] for x in r.json()]
        df["week_mm"] = [round(sum(v or 0 for v in x["daily"]["precipitation_sum"]), 1) for x in r.json()]
        _cache.update(t=time.time(), df=df)
    except requests.RequestException:
        return _cache["df"]
    return _cache["df"]

def decide(fill, week_mm):
    """Team assumptions: full >= 90 %, low <= 40 %, heavy rain >= 30 mm in 7 days."""
    wet = week_mm >= 30
    if fill >= 90 and wet: return "Release water early", "#c0392b"
    if fill >= 90: return "Watch closely", "#e67e22"
    if fill <= 20: return "Restrict use, protect drinking water", "#7b241c"
    if fill <= 40: return "Save water", "#d4ac0d"
    if wet: return "Monitor heavy rain", "#8e44ad"
    return "Normal operation", "#1e8449"

def decisions():
    w = weather()
    week = w.groupby("basin_id").week_mm.max() if w is not None else {}
    d = latest.copy()
    d["week_mm"] = d.basin_id.map(week)
    res = [decide(f, m) for f, m in zip(d.filling_rate_pct, d.week_mm)]
    d["decision"] = [a for a, _ in res]
    d["color"] = [c for _, c in res]
    return d

def dam_points():
    client = MongoClient(os.getenv("MONGO_URL", "mongodb://localhost:27017"), serverSelectionTimeoutMS=4000)
    rows = []
    for x in client.water_mongo.dams.find({}, {"observations": 0, "satellite_surface": 0}):
        loc, name = x.get("location") or {}, x.get("name") or {}
        if "coordinates" in loc:
            lon, lat = loc["coordinates"]
        else:
            lat = loc.get("lat", loc.get("latitude"))
            lon = loc.get("lon", loc.get("lng", loc.get("longitude")))
        rows.append({"dam_id": x["_id"], "lat": lat, "lon": lon,
                     "name": name.get("fr") or name.get("en") or x["_id"],
                     "basin": x.get("basin_id") or "unknown", "river": x.get("river") or "unknown",
                     "built": x.get("year_built") or "unknown", "capacity": x.get("capacity_mcm"),
                     "purpose": x.get("purpose") or "unknown"})
    return pd.DataFrame(rows).dropna(subset=["lat", "lon"])
