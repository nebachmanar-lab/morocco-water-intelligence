import csv, json
from datetime import datetime, timezone
import requests
from pymongo import MongoClient

with open("1_raw/provinces.csv", encoding="utf-8-sig") as fh:
    provs = list(csv.DictReader(fh))

now = datetime.now(timezone.utc)
answers = []
for i in range(0, len(provs), 25):
    b = provs[i:i + 25]
    r = requests.get("https://api.open-meteo.com/v1/forecast", params={
        "latitude": ",".join(p["lat"] for p in b),
        "longitude": ",".join(p["lon"] for p in b),
        "current": "temperature_2m,precipitation",
        "daily": "precipitation_sum",
        "timezone": "Africa/Casablanca"}, timeout=30)
    r.raise_for_status()
    data = r.json()
    answers.extend(data if isinstance(data, list) else [data])

stamp = now.strftime("%Y-%m-%d_%H%M")
with open(f"1_raw/openmeteo_{stamp}.json", "w", encoding="utf-8") as out:
    json.dump(answers, out)                      # raw copy, never edited

docs = [{"province": p["province"], "hcp_code": p["hcp_code"],
         "location": {"lat": float(p["lat"]), "lon": float(p["lon"])},
         "fetched_at": now, "current": a["current"],
         "daily": [{"date": day, "precipitation_mm": mm}
                   for day, mm in zip(a["daily"]["time"], a["daily"]["precipitation_sum"])]}
        for p, a in zip(provs, answers)]

col = MongoClient("mongodb://localhost:27017")["water_mongo"]["weather_live"]
col.insert_many(docs)
col.create_index("province")
print(col.count_documents({}), "provinces saved")
top = sorted(docs, key=lambda x: -max(v["precipitation_mm"] or 0 for v in x["daily"]))[:3]
for x in top:
    print(x["province"], max(v["precipitation_mm"] or 0 for v in x["daily"]), "mm max in 7 days")