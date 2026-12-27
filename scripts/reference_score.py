#!/usr/bin/env python3
"""Independent Python version of the final scoring rules (design section 3).

The Swift tests must reproduce its output on the recorded responses.
Usage: python3 scripts/reference_score.py   (writes Fixtures/expected.json)
"""
import json
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../ActivityCore/Tests/ActivityCoreTests/Fixtures")
ORDER = ["skiing", "surfing", "outdoor", "indoor"]


def band(x, points):
    if x <= points[0][0]:
        return points[0][1]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return points[-1][1]


def outdoor(rain, temp, sun_share, wind, gust, storm):
    if None in (rain, temp, sun_share, wind, gust, storm):
        return None
    base = (.40 * band(rain, [(0, 100), (1, 85), (5, 40), (10, 0)])
            + .35 * band(temp, [(-10, 0), (10, 40), (15, 60), (20, 90), (24, 100), (30, 70), (35, 0)])
            + .15 * band(sun_share, [(0, 10), (.8, 100)])
            + .10 * band(wind, [(20, 100), (50, 0)]))
    return min(base, band(gust, [(50, 100), (80, 10)]), band(temp, [(-25, 10), (-10, 100), (35, 100), (42, 10)]), 50 if storm else 100)


def surfing(height, period, wind, storm):
    if None in (height, period, wind, storm):
        return None
    h = band(height, [(.3, 0), (.6, 60), (1, 100), (2, 100), (3, 50), (4, 20), (5, 0)])
    base = .5 * h + .3 * band(period, [(5, 0), (8, 60), (11, 100)]) + .2 * band(wind, [(10, 100), (40, 0)])
    return min(base, h, band(wind, [(25, 100), (45, 10)]), 25 if period < 5.5 else 100, 30 if storm else 100)


def skiing(depth, temp, fresh, wind, sun, gust):
    if None in (depth, temp, fresh, wind, sun, gust):
        return None
    base = (.35 * band(depth, [(.05, 0), (.3, 60), (.5, 85), (.7, 100)])
            + .20 * band(temp, [(-30, 0), (-20, 30), (-10, 100), (3, 100), (10, 30), (15, 0)])
            + .15 * band(fresh, [(0, 60), (10, 100), (20, 100), (40, 60)])
            + .15 * band(wind, [(15, 100), (40, 0)])
            + .15 * band(sun, [(0, 30), (5, 100)]))
    return min(base, band(depth, [(.05, 0), (.15, 100)]), band(gust, [(60, 100), (85, 10)]))


def load(name):
    path = os.path.join(ROOT, name + ".json")
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else None


def by_day(response, field, daytime=True):
    """{date: [(hour, value or None)]} for one hourly field."""
    out = {}
    for t, v in zip(response["hourly"]["time"], response["hourly"][field]):
        hour = int(t[11:13])
        if not daytime or 8 <= hour <= 18:
            out.setdefault(t[:10], []).append((hour, v))
    return out


def reduce(response, field, how, daytime=True):
    out = {}
    for day, values in by_day(response, field, daytime).items():
        known = [v for _, v in values if v is not None]
        out[day] = how(known) if known else None
    return out


def daily(response, field):
    return dict(zip(response["daily"]["time"], response["daily"][field]))


def repaired_depth(response, days):
    raw, snow, out, previous = reduce(response, "snow_depth", max, daytime=False), daily(response, "snowfall_sum"), {}, None
    for day in days:
        depth = raw.get(day)
        if depth is not None and previous is not None and snow.get(day) is not None:
            depth = min(depth, previous + snow[day] / 100)
        out[day] = depth
        previous = depth
    return out


def rain_total(response):
    """No total for a day with an hour missing, because it would look drier than it is."""
    return {day: None if any(v is None for _, v in hours) else sum(v for _, v in hours) for day, hours in by_day(response, "precipitation").items()}


def gusts(response):
    wind, gust = reduce(response, "wind_speed_10m", max), reduce(response, "wind_gusts_10m", max)
    return wind, {d: None if wind[d] is None else max(wind[d], gust[d] if gust[d] is not None else 0) for d in wind}


def storms(town, storm):
    fields = ("weather_code", "cape", "precipitation")
    icon = {t: tuple(storm["hourly"][f][i] for f in fields) for i, t in enumerate(storm["hourly"]["time"])}
    out = {}
    for i, t in enumerate(town["hourly"]["time"]):
        if not 8 <= int(t[11:13]) <= 18:
            continue
        hour = icon.get(t)
        if hour is None or None in hour:
            hour = tuple(town["hourly"][f][i] for f in fields)
        if None in hour:
            out.setdefault(t[:10], None)
            continue
        code, cape, rain = hour
        out[t[:10]] = bool(out.get(t[:10])) or 95 <= code <= 99 or (cape >= 1000 and rain >= .1)
    return out


def week(scores, best):
    known = [s for s in scores if s is not None]
    if not known:
        return None
    top = sorted(known, reverse=True)[:best]
    return sum(top) / len(top)


def score_place(name, area):
    town, storm, sea, ski = (load(name + "_" + k) for k in ("town", "storm", "sea", "ski"))
    days = town["daily"]["time"]
    wind, gust = gusts(town)
    storm_flag = storms(town, storm)
    rain = rain_total(town)
    temp, sun, light = (daily(town, f) for f in ("temperature_2m_max", "sunshine_duration", "daylight_duration"))
    mean = lambda v: sum(v) / len(v)
    height, period = reduce(sea, "wave_height", mean), reduce(sea, "wave_period", mean)
    result = {k: [] for k in ORDER}
    town_depth = repaired_depth(town, days)
    if ski:
        ski_wind, ski_gust = gusts(ski)
        ski_depth = repaired_depth(ski, days)
        ski_temp, ski_snow, ski_sun = (daily(ski, f) for f in ("temperature_2m_max", "snowfall_sum", "sunshine_duration"))
    for d in days:
        share = None if sun[d] is None or light[d] is None else sun[d] / light[d] if light[d] else 0
        out = outdoor(rain[d], temp[d], share, wind[d], gust[d], storm_flag[d])
        result["outdoor"].append(out)
        result["indoor"].append(None if out is None else 40 + .6 * (100 - out))
        result["surfing"].append(surfing(height.get(d), period.get(d), wind[d], storm_flag[d]))
        if ski:
            depths = [x for x in (town_depth[d], ski_depth[d]) if x is not None]
            middle = None if ski_temp[d] is None else ski_temp[d] + .0065 * (area["top"] - area["base"]) / 2
            result["skiing"].append(skiing(max(depths) if depths else None, middle, ski_snow[d], ski_wind[d], None if ski_sun[d] is None else ski_sun[d] / 3600, ski_gust[d]))
        else:
            result["skiing"].append(None)
    weeks = {k: week(v, 7 if k == "indoor" else 3) for k, v in result.items()}
    ranking = sorted(ORDER, key=lambda k: (weeks[k] is None, -(weeks[k] or 0), ORDER.index(k)))
    return {"days": days, "scores": result, "week": weeks, "ranking": ranking}


if __name__ == "__main__":
    areas = json.load(open(os.path.join(ROOT, "ski_choice.json"), encoding="utf-8"))
    expected = {name: score_place(name, area) for name, area in areas.items()}
    with open(os.path.join(ROOT, "expected.json"), "w", encoding="utf-8") as f:
        json.dump(expected, f, indent=1)
    for name, r in expected.items():
        print(name, r["ranking"], {k: None if v is None else round(v) for k, v in r["week"].items()})
        for k in ORDER:
            print("   ", k, [None if s is None else round(s) for s in r["scores"][k]])
