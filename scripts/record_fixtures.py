#!/usr/bin/env python3
"""Record real Open-Meteo responses for the tests, using the app's own requests."""
import json
import os
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../ActivityCore/Tests/ActivityCoreTests/Fixtures")
FORECAST = "https://api.open-meteo.com/v1/forecast"
MARINE = "https://marine-api.open-meteo.com/v1/marine"
SEARCH = "https://geocoding-api.open-meteo.com/v1/search"
COMMON = {"timezone": "auto", "forecast_days": 7}
TOWN = {"hourly": "wind_speed_10m,wind_gusts_10m,wind_direction_10m,precipitation,snow_depth,weather_code,cape",
        "daily": "temperature_2m_max,snowfall_sum,sunshine_duration,daylight_duration"}
STORM = {"hourly": "weather_code,cape,precipitation", "models": "icon_seamless"}
SKI = {"hourly": "wind_speed_10m,wind_gusts_10m,snow_depth", "daily": "temperature_2m_max,snowfall_sum,sunshine_duration"}
SEA = {"hourly": "wave_height,wave_period"}
PLACES = {"newquay": (50.4155, -5.0732), "mayrhofen": (47.1667, 11.8667), "london": (51.5085, -0.1257), "chicago": (41.85, -87.65)}


def get(name, base, params):
    url = base + "?" + urllib.parse.urlencode(params, safe=",")
    for attempt in range(4):
        try:
            body = json.load(urllib.request.urlopen(url, timeout=15))
            break
        except Exception as error:
            print("retry", name, error)
            time.sleep(2 + 2 * attempt)
    else:
        raise SystemExit("failed: " + name)
    with open(os.path.join(ROOT, name + ".json"), "w", encoding="utf-8") as f:
        json.dump(body, f, ensure_ascii=False, separators=(",", ":"))
    print(name, "ok")


def pick(lat, lon):
    import math
    rows = json.load(open(os.path.join(ROOT, "../../../Sources/ActivityCore/SkiAreas/Resources/ski_areas.json"), encoding="utf-8"))
    areas = [dict(zip(("name", "lat", "lon", "base", "top", "lifts"), r)) for r in rows]

    def km(a):
        p = math.pi / 180
        x = math.sin((a["lat"] - lat) * p / 2) ** 2 + math.cos(lat * p) * math.cos(a["lat"] * p) * math.sin((a["lon"] - lon) * p / 2) ** 2
        return 12742 * math.asin(math.sqrt(x))

    near = [(a["lifts"] / (km(a) + 5) ** 2, a) for a in areas if km(a) <= 25]
    return max(near, key=lambda t: t[0])[1] if near else None


if __name__ == "__main__":
    chosen, jobs = {}, []
    for name, (lat, lon) in PLACES.items():
        at = {"latitude": lat, "longitude": lon, **COMMON}
        jobs += [(name + "_town", FORECAST, {**at, **TOWN}), (name + "_storm", FORECAST, {**at, **STORM}), (name + "_sea", MARINE, {**at, **SEA})]
        area = chosen[name] = pick(lat, lon)
        if area:
            jobs.append((name + "_ski", FORECAST, {"latitude": area["lat"], "longitude": area["lon"], "elevation": area["top"], **COMMON, **SKI}))
    for name, query in (("search_newquay", "Newquay"), ("search_none", "zzzzqqq"), ("search_singapore", "Singapore")):
        jobs.append((name, SEARCH, {"name": query, "count": 10, "language": "en", "format": "json"}))
    with open(os.path.join(ROOT, "ski_choice.json"), "w", encoding="utf-8") as f:
        json.dump(chosen, f, ensure_ascii=False, indent=1)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda job: get(*job), jobs))
