# Morocco Water Intelligence

A data project on water imbalance in Morocco: dam levels, rainfall, drought and floods, with a dashboard and an Airflow pipeline.

## Contents

| Folder | Content |
|---|---|
| `1_raw/` | Source data |
| `2_clean/` | Province and basin mapping |
| `scripts/` | Loading into PostgreSQL and MongoDB |
| `mongo_export/` | MongoDB collections |
| `water_dashboard_dark/` | Flask dashboard and model outputs |
| `dags/` | Airflow prediction pipeline |

## Dashboard

Requires PostgreSQL and MongoDB. See `water_dashboard_dark/README.md`.

## Airflow pipeline

`water_ml_pipeline` checks the input files, then runs dam fill forecasts, dam risk scores and a flood simulation in parallel, and prints a summary.

It uses saved models and is triggered manually. The dam forecast assumes normal rainfall next month. The flood results are **simulated** with random rainfall.

Copy the contents of `dags/` into your Airflow DAGs folder, then trigger `water_ml_pipeline`. It needs `pandas`, `numpy`, `joblib` and `scikit-learn`.

## Not included

Model training code, the PostgreSQL schema and the large daily weather file.
