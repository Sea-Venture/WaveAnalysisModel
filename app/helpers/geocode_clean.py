import requests
import urllib.parse


def geocode_city(city_name: str):
    """Return (latitude, longitude, name) for the given city_name using Open-Meteo geocoding API."""
    if not city_name or not isinstance(city_name, str):
        raise ValueError("city_name must be a non-empty string")

    base = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": city_name, "count": 1, "language": "en", "format": "json"}
    url = f"{base}?{urllib.parse.urlencode(params)}"

    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    results = data.get("results") or []
    if not results:
        raise ValueError(f"City '{city_name}' not found. Try a coastal city like 'Galle'.")

    r = results[0]
    return r.get("latitude"), r.get("longitude"), r.get("name")
