#!/usr/bin/env python3
"""Build the bundled ski-area list from OpenSkiData.

Usage: python3 scripts/build_ski_areas.py ski_areas.geojson
Get the input from https://tiles.openskimap.org/geojson/ski_areas.geojson (at most one download a day).

Keeps operating downhill areas with at least one lift and 100 m of height difference.
Each output row is [name, latitude, longitude, base m, top m, lifts].
Input and output are ODbL: Data from OpenSkiData / OpenSkiMap.org, (c) OpenStreetMap contributors.
"""
import json
import os
import sys

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../ActivityCore/Sources/ActivityCore/SkiAreas/Resources/ski_areas.json")


def centre(geometry):
    points = []

    def walk(c):
        if isinstance(c[0], (int, float)):
            points.append(c)
        else:
            for x in c:
                walk(x)

    walk(geometry["coordinates"])
    return [(min(p[i] for p in points) + max(p[i] for p in points)) / 2 for i in (0, 1)]


def main(path):
    areas = []
    for feature in json.load(open(path, encoding="utf-8"))["features"]:
        p = feature["properties"]
        if "downhill" not in p["activities"] or p["status"] != "operating":
            continue
        stats = p.get("statistics") or {}
        lifts, runs = stats.get("lifts") or {}, stats.get("runs") or {}
        count = sum(x["count"] for x in lifts.get("byType", {}).values())
        heights = [(x.get("minElevation"), x["maxElevation"]) for x in (lifts, runs, stats) if x.get("maxElevation") is not None]
        if not count or not heights:
            continue
        base, top = min(h[0] for h in heights), max(h[1] for h in heights)
        if top - base < 100:
            continue
        lon, lat = centre(feature["geometry"])
        areas.append([p["name"] or "", round(lat, 3), round(lon, 3), round(base), round(top), count])
    areas.sort(key=lambda a: (a[1], a[2], a[0]))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(json.dumps(a, ensure_ascii=False, separators=(",", ":")) for a in areas) + "\n]\n")
    print(len(areas), "areas,", os.path.getsize(OUT) // 1024, "KB")


if __name__ == "__main__":
    main(sys.argv[1])
