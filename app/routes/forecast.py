from flask import Blueprint, request, jsonify
import pandas as pd

from app.helpers.geocode_clean import geocode_city
from app.helpers.wavedata import fetch_wave_data

bp = Blueprint("forecast", __name__)


def assess_surf_safety(h, p):
    if pd.isna(h):
        return "unknown"
    if h < 1.0 and (pd.isna(p) or p >= 6):
        return "safe"
    if 1.0 <= h <= 2.0:
        return "caution"
    return "unsafe"


@bp.route("/forecast")
def forecast():
    city = request.args.get("city")
    if not city:
        return jsonify({"error": "please provide ?city=CityName"}), 400

    try:
        lat, lon, name = geocode_city(city)
    except Exception as e:
        return jsonify({"error": str(e)}), 400

    try:
        df = fetch_wave_data(lat, lon, past_days=0, forecast_days=2)
    except Exception as e:
        return jsonify({"error": f"failed to fetch wave data: {e}"}), 500

    tz = df["time"].dt.tz
    now = pd.Timestamp.now(tz=tz) if tz is not None else pd.Timestamp.now()
    next_10 = df[df["time"] > now].head(10)

    if next_10.empty:
        return jsonify({"city": name, "lat": lat, "lon": lon, "message": "No upcoming forecast entries to assess."})

    statuses = []
    items = []
    for row in next_10.itertuples(index=False):
        h = getattr(row, "wave_height", None)
        p = getattr(row, "wave_period", None)
        status = assess_surf_safety(h, p)
        statuses.append(status)
        items.append({
            "time": str(getattr(row, "time")),
            "wave_height": None if pd.isna(h) else float(h),
            "wave_period": None if pd.isna(p) else float(p),
            "status": status,
        })

    if "unsafe" in statuses:
        verdict = "Not safe to surf"
    elif "caution" in statuses:
        verdict = "Caution — not recommended for beginners"
    elif len(statuses) > 0 and all(s == "safe" for s in statuses):
        verdict = "Safe to surf"
    else:
        verdict = "Unknown — insufficient data"

    return jsonify({"city": name, "lat": lat, "lon": lon, "verdict": verdict, "items": items})
