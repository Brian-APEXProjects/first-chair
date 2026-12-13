"""10-day weather outlook for each area's town, from Open-Meteo (open-meteo.com, CC BY 4.0).

One request covers every town. It is a forecast for the town's location, not a resort report
and not the summit, and the app says so. If the request fails the board carries no forecast:
an old forecast is never shown as current."""
import json, urllib.parse

DAILY = "weather_code,temperature_2m_max,temperature_2m_min,snowfall_sum,precipitation_probability_max,wind_speed_10m_max"
URL = "https://api.open-meteo.com/v1/forecast?"

def fetch_all(towns, get):
    """towns: {"Town, ST": {"lat","lon"}} -> {"Town, ST": [day, ...]}"""
    names = sorted(towns)
    q = {"latitude": ",".join(str(towns[n]["lat"]) for n in names), "longitude": ",".join(str(towns[n]["lon"]) for n in names),
         "daily": DAILY, "temperature_unit": "fahrenheit", "wind_speed_unit": "mph", "precipitation_unit": "inch",
         "timezone": "America/New_York", "forecast_days": 10}
    data = json.loads(get(URL + urllib.parse.urlencode(q, safe=",")))
    if isinstance(data, dict): data = [data]
    if len(data) != len(names): raise ValueError("forecast count does not match town count")
    out = {}
    for name, loc in zip(names, data):
        d = loc["daily"]
        out[name] = [{"date": d["time"][i], "weatherCode": d["weather_code"][i],
                      "highF": d["temperature_2m_max"][i], "lowF": d["temperature_2m_min"][i],
                      "snowIn": d["snowfall_sum"][i], "precipChancePct": d["precipitation_probability_max"][i],
                      "windMph": d["wind_speed_10m_max"][i]} for i in range(len(d["time"]))]
    return out
