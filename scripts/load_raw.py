import os, glob, csv
import psycopg2

conn = psycopg2.connect(host="localhost", port=5433, dbname="water_db",
                        user="postgres", password=os.environ["DB_PASSWORD"])
conn.set_client_encoding("UTF8")
cur = conn.cursor()

for f in sorted(glob.glob("1_raw/*.csv")):
    name = os.path.basename(f)
    if name.startswith(("Metadata_", "API_")):
        continue
    table = name[:-4]
    with open(f, encoding="utf-8-sig", newline="") as fh:
        header = fh.readline()
        if header.startswith("#"):          # comment line (dotation file)
            header = fh.readline()
        cols = [c.strip().lower() for c in next(csv.reader([header]))]
        cur.execute(f'DROP TABLE IF EXISTS raw."{table}"')
        cur.execute(f'CREATE TABLE raw."{table}" ('
                    + ", ".join(f'"{c}" TEXT' for c in cols) + ")")
        cur.copy_expert(f'COPY raw."{table}" FROM STDIN WITH (FORMAT csv)', fh)
    cur.execute(f'SELECT COUNT(*) FROM raw."{table}"')
    print(table, cur.fetchone()[0], "rows")

conn.commit()
conn.close()