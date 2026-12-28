import requests
r = requests.get("https://api.open-meteo.com/v1/forecast", params={
    "latitude": 34.02, "longitude": -6.84,   # Rabat
    "current": "temperature_2m,precipitation",
    "daily": "precipitation_sum", "timezone": "Africa/Casablanca"},
    timeout=20)
r.raise_for_status()
print(r.json())