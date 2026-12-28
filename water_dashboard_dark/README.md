# HydroWatch — Morocco Water Intelligence

A redesigned dark dashboard for the existing Morocco water-imbalance project.
It keeps the original Flask `/api` contract and PostgreSQL / MongoDB / Open-Meteo data pipeline, while replacing the frontend with a responsive dark interface.

## Included
- `server.py` — Flask server (port 8060)
- `data.py` — existing PostgreSQL, MongoDB and Open-Meteo data logic
- `web/index.html` — redesigned dashboard with Overview, Decision Center, Water Map, Rain & Drought, Dam Monitoring, Water Consumption and Solutions Lab
- Water Map uses the no-key OpenStreetMap basemap with real mapped roads, place names, rivers and lakes. Dam and reservoir records are shown as named database markers. Reservoir boundary polygons are not present in the current SQL result, so exact outlines are shown only where OpenStreetMap has mapped them.
- `requirements.txt` — Python dependencies
- `.env.example` — environment variable template

## 1. Install
Open PowerShell in this folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 2. Configure database connections
Set the PostgreSQL connection string and MongoDB URL in PowerShell before starting the app.
Use your real database name and password:

```powershell
$env:DATABASE_URL = "postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/YOUR_DATABASE"
$env:MONGO_URL = "mongodb://localhost:27017"
```

Do not include angle brackets in the actual connection string. If your password contains special URL characters, URL-encode them.

## 3. Run
```powershell
py server.py
```

Then open: http://127.0.0.1:8060

## Notes
- The dashboard uses CDN-hosted Chart.js, Leaflet, Lucide icons and Google Fonts. The map uses Esri Dark Gray base and label tiles (no API key required). Internet access is required for these visual assets.
- The source data logic and decision thresholds from the original project have been retained. The interface does not invent new measurements.
- The app expects the PostgreSQL schemas/views and MongoDB database/collections used by your original project.
- The default Flask development server is intended for local coursework/demo use.
