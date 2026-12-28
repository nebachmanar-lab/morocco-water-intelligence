import os, glob, csv
import psycopg2

conn = psycopg2.connect(host="localhost", port=5433, dbname="water_db",
                        user="postgres", password=os.environ["DB_PASSWORD"])
conn.set_client_encoding("UTF8")
cur = conn.cursor()
cur.execute("DROP TABLE IF EXISTS raw.worldbank_withdrawals")
cur.execute("""CREATE TABLE raw.worldbank_withdrawals (
    indicator_code TEXT, indicator_name TEXT, year TEXT, value TEXT)""")

for f in sorted(glob.glob("1_raw/API_*.csv")):
    with open(f, encoding="utf-8-sig", newline="") as fh:
        rows = csv.reader(fh)
        for r in rows:
            if r and r[0] == "Country Name":
                header = r
                break
        for r in rows:
            if len(r) > 4 and r[1] == "MAR":
                for year, val in zip(header[4:], r[4:]):
                    if year.strip().isdigit() and val.strip() != "":
                        cur.execute(
                            "INSERT INTO raw.worldbank_withdrawals VALUES (%s,%s,%s,%s)",
                            (r[3], r[2], year, val))
cur.execute("""SELECT indicator_code, COUNT(*) FROM raw.worldbank_withdrawals
               GROUP BY indicator_code ORDER BY 1""")
for row in cur.fetchall():
    print(row)
conn.commit()
conn.close()