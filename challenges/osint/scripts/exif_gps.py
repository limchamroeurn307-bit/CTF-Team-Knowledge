#!/usr/bin/env python3
"""exif_gps.py - GPS position, time and camera from photo metadata, with map links.

    python3 exif_gps.py photo.jpg
    python3 exif_gps.py photos/*.jpg --csv places.csv     # also list the nearest known places from a CSV (name,lat,lon)

Prints decimal coordinates, altitude/direction if present, capture time, camera, and links for
OpenStreetMap / Google Maps / Google Street View. Needs Pillow. Most social networks strip EXIF:
no GPS in a downloaded image is normal; use visual geolocation instead.
"""
import argparse
import csv
import math

from PIL import Image


def dec(v, ref):
    d, m, s = (float(x) for x in v)
    return (d + m / 60 + s / 3600) * (-1 if ref in ("S", "W") else 1)


def km(a, b, c, d):
    p = math.pi / 180
    h = math.sin((c - a) * p / 2) ** 2 + math.cos(a * p) * math.cos(c * p) * math.sin((d - b) * p / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("images", nargs="+")
    ap.add_argument("--csv", help="CSV with name,lat,lon to rank nearby places")
    a = ap.parse_args()
    places = list(csv.DictReader(open(a.csv))) if a.csv else []
    for path in a.images:
        exif = Image.open(path).getexif()
        gps = exif.get_ifd(0x8825)
        sub = exif.get_ifd(0x8769)
        when = sub.get(0x9003) or exif.get(0x0132)
        cam = " ".join(str(x) for x in (exif.get(0x010F), exif.get(0x0110)) if x)
        print(f"{path}: camera={cam or '-'} time={when or '-'}")
        if not gps or 2 not in gps:
            print("  no GPS tags")
            continue
        lat, lon = dec(gps[2], gps.get(1, "N")), dec(gps[4], gps.get(3, "E"))
        print(f"  position: {lat:.6f}, {lon:.6f}")
        if 6 in gps:
            print(f"  altitude: {float(gps[6]):.1f} m {'below' if gps.get(5) == 1 else 'above'} sea level")
        if 17 in gps:
            print(f"  camera direction: {float(gps[17]):.0f}°")
        print(f"  OSM:     https://www.openstreetmap.org/?mlat={lat:.6f}&mlon={lon:.6f}#map=18/{lat:.6f}/{lon:.6f}")
        print(f"  Google:  https://www.google.com/maps?q={lat:.6f},{lon:.6f}")
        print(f"  Street:  https://www.google.com/maps/@?api=1&map_action=pano&viewpoint={lat:.6f},{lon:.6f}")
        for dist, name in sorted((km(lat, lon, float(p["lat"]), float(p["lon"])), p["name"]) for p in places)[:3]:
            print(f"  near: {dist * 1000:8.0f} m  {name}")


if __name__ == "__main__":
    main()
