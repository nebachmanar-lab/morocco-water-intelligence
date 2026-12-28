import json
import os
from pathlib import Path

import pandas as pd
from flask import Flask, jsonify, send_from_directory
from pymongo import MongoClient

from data import rain, latest, use, prov, weather, dam_points, sql

app = Flask(__name__)

# ML exports are kept separate from PostgreSQL. By default, the folder is
# ../ml_outputs relative to this file; override with ML_OUTPUT_DIR if needed.
ML_OUTPUT_DIR = Path(os.getenv(
    "ML_OUTPUT_DIR",
    str(Path(__file__).resolve().parent.parent / "ml_outputs")
))

def records(df):
    """Convert a DataFrame to JSON-safe records (NaN becomes null)."""
    if df is None or df.empty:
        return []
    return json.loads(df.to_json(orient="records", date_format="iso"))

def load_ml_csv(filename):
    """Read one exported ML CSV without affecting the SQL data pipeline."""
    path = ML_OUTPUT_DIR / filename
    if not path.exists():
        return []
    try:
        return records(pd.read_csv(path))
    except Exception as exc:
        app.logger.exception("Could not read ML output %s", filename)
        return {"_error": str(exc), "_file": filename}

def load_ml_outputs():
    """Load only exported results needed by the dashboard; never load PKL files."""
    files = {
        "dam_forecast": "dam_forecast.csv",
        "dam_risk_probabilities": "dam_risk_probabilities.csv",
        "drought_outlook_provinces": "drought_outlook_provinces.csv",
        "basin_risk": "basin_risk.csv",
        "basin_actions": "basin_actions.csv",
        "solution_proposals": "solution_proposals.csv",
        "basin_monthly_status": "basin_monthly_status.csv",
        "flood_events_detected": "flood_events_detected.csv",
        "flood_forecast_7d": "flood_forecast_7d.csv",
        "dam_flood_alerts": "dam_flood_alerts.csv",
        "model_metrics": "model_metrics.csv",
        "risk_models_metrics": "risk_models_metrics.csv",
        "province_profiles": "province_profiles.csv",
        "water_use_daily": "water_use_daily.csv",
        "transfer_suggestions": "transfer_suggestions.csv",
    }
    output = {key: load_ml_csv(filename) for key, filename in files.items()}
    output["available"] = any(
        isinstance(output[key], list) and len(output[key]) > 0
        for key in files
    )
    output["forecast_origin"] = "2026-11"
    output["dam_forecast_for"] = "2026-12"
    output["drought_outlook_for"] = "2026-11"
    output["weather_snapshot"] = "2026-12-14"
    return output

# Existing PostgreSQL query retained exactly as in the supplied dashboard.
res = sql("SELECT name, lat, lon, max_water_km2 FROM source.reservoir")

@app.get("/")
def home():
    return send_from_directory("web", "index.html")

@app.get("/api")
def api():
    w, dams, sol, ev, error = weather(), [], [], [], None
    try:
        db = MongoClient(
            os.getenv("MONGO_URL", "mongodb://localhost:27017"),
            serverSelectionTimeoutMS=4000
        ).water_mongo
        sol, ev = list(db.solutions.find()), list(db.events.find())
        dams = records(
            dam_points().merge(
                latest[["dam_id", "filling_rate_pct", "obs_date"]],
                on="dam_id",
                how="left"
            )
        )
    except Exception as exc:
        error = f"MongoDB: {exc}"

    # PostgreSQL-backed response fields remain unchanged. ML is additive.
    body = dict(
        dams=dams,
        solutions=sol,
        events=ev,
        error=error,
        live=w is not None,
        prov=records(prov if w is None else w),
        res=records(res),
        rain=records(rain[rain.month >= "2025-11-01"]),
        use=records(use[use.year == use.year.max()]),
        ml=load_ml_outputs(),
    )
    return app.response_class(
        json.dumps(body, default=str, allow_nan=False),
        mimetype="application/json"
    )

if __name__ == "__main__":
    app.run(port=8060)
