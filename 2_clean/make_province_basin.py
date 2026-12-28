import json, glob, math
import pandas as pd

# 1. dams: position + basin (from Atlas Labs JSON)
dams = []
for f in glob.glob("1_raw/dams_json/dams/*.json"):
    m = json.load(open(f, encoding="utf-8"))["meta"]
    if m.get("lat") and m.get("basin_id"):
        dams.append((m["lat"], m["lon"], m["basin_id"]))

def km(a, b, c, d):
    p = math.pi / 180
    x = (math.sin((c-a)*p/2)**2 +
         math.cos(a*p)*math.cos(c*p)*math.sin((d-b)*p/2)**2)
    return 12742 * math.asin(math.sqrt(x))

# 2. provinces: basin of the 3 nearest dams (majority)
prov = pd.read_csv("1_raw/provinces.csv", encoding="utf-8")
rows = []
for _, p in prov.iterrows():
    near = sorted((km(p.lat, p.lon, d[0], d[1]), d[2]) for d in dams)[:3]
    basins = [b for _, b in near]
    rows.append({"province": p.province, "hcp_code": p.hcp_code,
                 "basin_id": max(set(basins), key=basins.count),
                 "dist_km": round(near[0][0], 1)})

pd.DataFrame(rows).to_csv("2_clean/province_basin.csv", index=False,
                          encoding="utf-8")
print(len(rows), "provinces mapped")