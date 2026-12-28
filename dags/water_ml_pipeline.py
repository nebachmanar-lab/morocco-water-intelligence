from pathlib import Path
from airflow.sdk import dag, task

BASE = Path(__file__).parent / "water"
OUT = BASE / "results"


@dag(dag_id="water_ml_pipeline", schedule=None)
def water_ml_pipeline():

    @task
    def check_files():
        for name in ["dam_features_latest.csv", "dam_fill_model.pkl",
                     "risk_models.pkl", "flood_forecast_7d.csv"]:
            if not (BASE / name).exists():
                raise FileNotFoundError(name)
        OUT.mkdir(exist_ok=True)

    @task
    def forecast_dams():
        import joblib, pandas as pd
        b = joblib.load(BASE / "dam_fill_model.pkl")
        x = pd.read_csv(BASE / "dam_features_latest.csv")
        x["rain_next"] = x.rain_next_normal_mm
        x["rain_next_pct"] = 100
        fill = (x.fill_t + b["point_model"].predict(x[b["features"]])).clip(0, 100)
        x[["dam", "name", "basin"]].assign(fill_next_month=fill.round(2)).to_csv(
            OUT / "dam_forecast.csv", index=False)
        print(len(x), "dams forecast")

    @task
    def dam_risk():
        import joblib, pandas as pd
        r = joblib.load(BASE / "risk_models.pkl")
        x = pd.read_csv(BASE / "dam_features_latest.csv")
        x["rain_next_norm"] = x.rain_next_normal_mm
        res = x[["dam", "name", "basin"]].copy()
        for name, model in r["dam_models"].items():
            res["p_" + name] = model.predict_proba(x[r["dam_features"]])[:, 1].round(3)
        res.to_csv(OUT / "dam_risk.csv", index=False)
        print(len(res), "dams scored")

    @task
    def simulate_floods():
        import numpy as np, pandas as pd
        x = pd.read_csv(BASE / "flood_forecast_7d.csv")[["province", "basin"]]
        x["simulated_rain_7d_mm"] = np.random.default_rng(42).gamma(1.5, 12, len(x)).round(1)
        x["heavy_rain"] = x.simulated_rain_7d_mm >= 30
        x["data_type"] = "SIMULATED"
        x.to_csv(OUT / "flood_simulation.csv", index=False)
        print(int(x.heavy_rain.sum()), "provinces above 30 mm (SIMULATED)")

    @task
    def summary():
        import pandas as pd
        for f in sorted(OUT.glob("*.csv")):
            print(f.name, len(pd.read_csv(f)), "rows")

    check_files() >> [forecast_dams(), dam_risk(), simulate_floods()] >> summary()


water_ml_pipeline()
