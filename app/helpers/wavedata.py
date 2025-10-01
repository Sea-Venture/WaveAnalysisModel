import requests
import pandas as pd


def fetch_wave_data(lat: float, lon: float, past_days: int = 7, forecast_days: int = 5) -> pd.DataFrame:
    """Fetch hourly marine (wave) data from Open-Meteo marine API.
    Returns a DataFrame with timezone-aware datetime in 'time' column, sorted.
    """
    url = "https://marine-api.open-meteo.com/v1/marine"
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "wave_height,wave_direction,wave_period,swell_wave_height,swell_wave_direction,swell_wave_period",
        "past_days": past_days,
        "forecast_days": forecast_days,
        "timezone": "auto",
    }
    resp = requests.get(url, params=params, timeout=15)
    resp.raise_for_status()
    data = resp.json()

    if "hourly" not in data:
        raise ValueError("API response missing 'hourly' data")

    hourly = data["hourly"]
    df = pd.DataFrame({
        "time": pd.to_datetime(hourly["time"]),
        "wave_height": hourly.get("wave_height"),
        "wave_direction": hourly.get("wave_direction"),
        "wave_period": hourly.get("wave_period"),
        "swell_height": hourly.get("swell_wave_height"),
        "swell_direction": hourly.get("swell_wave_direction"),
        "swell_period": hourly.get("swell_wave_period"),
    })

    # Ensure timezone-aware datetimes. If timezone was included by API 'auto' it will be tz-aware.
    if not pd.api.types.is_datetime64tz_dtype(df["time"]):
        # assume UTC if API returned naive datetimes
        df["time"] = df["time"].dt.tz_localize("UTC")

    df = df.sort_values("time").reset_index(drop=True)
    return df
