import os, psycopg2
from pymongo import MongoClient

atlas = {d["_id"]: d.get("capacity_mcm")
         for d in MongoClient("mongodb://localhost:27017")["water_mongo"]["dams"].find({}, {"capacity_mcm": 1})}

alias = {"charif-al-idrissi": "cherif_al_idrissi", "idriss-i": "idriss_1er",
         "sidi-mohamed-ben-abdellah": "sidi_mohammed_ben_abdellah",
         "bge-my-abdrhmane": "moulay_abderrahmane",
         "abou-el-abess-sebti": "abou_el_abbas_essabti"}

conn = psycopg2.connect(host="localhost", port=5433, dbname="water_db",
                        user="postgres", password=os.environ["DB_PASSWORD"])
cur = conn.cursor()
cur.execute("SELECT dam_id FROM source.dam WHERE capacity_mm3 IS NULL")
for (dam_id,) in cur.fetchall():
    key = alias.get(dam_id)
    if dam_id.startswith("sd-mohamed-ben-slimane"):
        key = "sidi_mohammed_ben_slimane_el_jazouli"
    key = key or dam_id.replace("-", "_")
    cap = atlas.get(key)
    if cap:
        cur.execute("UPDATE source.dam SET capacity_mm3 = %s WHERE dam_id = %s", (cap, dam_id))
        print("ok     ", dam_id, cap)
    else:
        print("MISSING", dam_id)
cur.execute("SELECT COUNT(*) FROM source.dam WHERE capacity_mm3 IS NOT NULL")
print(cur.fetchone()[0], "of 25 dams have a capacity")
conn.commit()
conn.close()