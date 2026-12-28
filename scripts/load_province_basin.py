import os, psycopg2
conn = psycopg2.connect(host="localhost", port=5433, dbname="water_db",
                        user="postgres", password=os.environ["DB_PASSWORD"])
conn.set_client_encoding("UTF8")
cur = conn.cursor()
cur.execute("DROP TABLE IF EXISTS raw.province_basin")
cur.execute("CREATE TABLE raw.province_basin (province TEXT, hcp_code TEXT, basin_id TEXT, dist_km TEXT)")
with open("2_clean/province_basin.csv", encoding="utf-8-sig", newline="") as fh:
    fh.readline()
    cur.copy_expert("COPY raw.province_basin FROM STDIN WITH (FORMAT csv)", fh)
cur.execute("SELECT COUNT(*) FROM raw.province_basin")
print(cur.fetchone()[0], "rows")
conn.commit()
conn.close()