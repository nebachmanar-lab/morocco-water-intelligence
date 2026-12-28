import os, glob, json
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values

conn = psycopg2.connect(host="localhost", port=5433, dbname="water_db",
                        user="postgres", password=os.environ["DB_PASSWORD"])
conn.set_client_encoding("UTF8")
cur = conn.cursor()

def txt(v):
    return None if pd.isna(v) else str(v)

# 1. Tensift daily files (wide format -> one row per dam per day)
cur.execute("DROP TABLE IF EXISTS raw.tensift_daily")
cur.execute("""CREATE TABLE raw.tensift_daily (source_file TEXT, sheet TEXT,
    day TEXT, dam TEXT, capacity_mm3 TEXT, reserve_mm3 TEXT, fill_rate_pct TEXT)""")
rows = []
for f in sorted(glob.glob("1_raw/data_barrages_tensift_*.xlsx")):
    x = pd.ExcelFile(f)
    sheet = x.sheet_names[0]
    df = x.parse(sheet, header=None)
    sub = next(i for i in range(len(df))
               if any(str(v).strip().upper() == "JOUR" for v in df.iloc[i]))
    cap = next(i for i in range(len(df))
               if any(str(v).upper().startswith("CAPACIT") for v in df.iloc[i]))
    c0 = next(j for j, v in enumerate(df.iloc[sub]) if str(v).strip().upper() == "JOUR")
    for j in range(c0 + 1, df.shape[1] - 1):
        if not str(df.iat[sub, j]).upper().startswith("RESERVE"):
            continue
        name = None
        for i in range(cap - 1, -1, -1):
            if pd.notna(df.iat[i, j]):
                name = str(df.iat[i, j]).strip()
                break
        capacity = txt(df.iat[cap, j])
        for i in range(sub + 1, len(df)):
            try:
                day = str(int(float(df.iat[i, c0])))
            except (TypeError, ValueError):
                break
            rows.append((os.path.basename(f), sheet, day, name, capacity,
                         txt(df.iat[i, j]), txt(df.iat[i, j + 1])))
execute_values(cur, "INSERT INTO raw.tensift_daily VALUES %s", rows)

# 2. Souss-Massa list
df = pd.read_excel("1_raw/barrage_souss_massa.xlsx", dtype=str)
df.columns = [c.strip().lower() for c in df.columns]
cur.execute("DROP TABLE IF EXISTS raw.souss_massa_dams")
cur.execute("CREATE TABLE raw.souss_massa_dams (" +
            ", ".join(f'"{c}" TEXT' for c in df.columns) + ")")
execute_values(cur, "INSERT INTO raw.souss_massa_dams VALUES %s",
               [tuple(txt(v) for v in r) for r in df.itertuples(index=False)])

# 3. MoroccoAPI
dams = json.load(open("1_raw/moroccoapi_dams/dams.json", encoding="utf-8"))
levels = json.load(open("1_raw/moroccoapi_dams/levels.json", encoding="utf-8"))
cur.execute("DROP TABLE IF EXISTS raw.moroccoapi_dams")
cur.execute("""CREATE TABLE raw.moroccoapi_dams (id TEXT, name_fr TEXT, name_ar TEXT, basin TEXT)""")
execute_values(cur, "INSERT INTO raw.moroccoapi_dams VALUES %s",
    [(d.get("id"), (d.get("name") or {}).get("fr"), (d.get("name") or {}).get("ar"),
      d.get("basin")) for d in dams])
keys = ["dam_id", "date", "date_basis", "capacity_mm3", "volume_mm3",
        "filling_rate_pct", "previous_year_filling_rate_pct", "source_id"]
cur.execute("DROP TABLE IF EXISTS raw.moroccoapi_levels")
cur.execute("CREATE TABLE raw.moroccoapi_levels (" + ", ".join(f"{k} TEXT" for k in keys) + ")")
execute_values(cur, "INSERT INTO raw.moroccoapi_levels VALUES %s",
    [tuple(None if l.get(k) is None else str(l.get(k)) for k in keys) for l in levels])

for t in ["tensift_daily", "souss_massa_dams", "moroccoapi_dams", "moroccoapi_levels"]:
    cur.execute(f"SELECT COUNT(*) FROM raw.{t}")
    print(t, cur.fetchone()[0], "rows")
conn.commit()
conn.close()