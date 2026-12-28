import pandas as pd, duckdb, os, time
src = "basin_monthly_status.csv"            # path to your CSV
out = "3_warehouse/lake/basin_monthly_status.parquet"
os.makedirs("3_warehouse/lake", exist_ok=True)
t = time.time(); df = pd.read_csv(src); df.to_parquet(out, index=False)
print("rows pandas:", len(df), "| export s:", round(time.time()-t, 3))
print("CSV KB:", os.path.getsize(src)//1024, "| Parquet KB:", os.path.getsize(out)//1024)
con = duckdb.connect()
print("rows DuckDB:", con.execute(f"SELECT COUNT(*) FROM read_parquet('{out}')").fetchone()[0])