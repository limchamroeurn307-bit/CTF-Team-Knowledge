# Photo geolocation from metadata (EXIF GPS)

> **Category:** OSINT · Geolocation · **Difficulty:** Beginner · **Owner:** all · **Lab demo:** `solves/s01_exif_geolocation.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Visual geolocation](../visual-geolocation/README.md) · [Web archives (Wayback Machine)](../web-archives/README.md)
> **Practice first:** exercise O01 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** The photo's own metadata contains GPS coordinates (and time/camera) that pinpoint where it was taken.
- **Objective:** Extract and convert the coordinates, then identify the place on a map.
- **Concepts:** EXIF GPS IFD, degrees/minutes/seconds → decimal, map lookups.
- **Typical difficulty:** Beginner (fastest geolocation win; always check first).

## Recognition

- *Where was this photo taken?* with an original file (not a screenshot or social-media re-upload).
- `exiftool` shows `GPS Position`.

## Prerequisites

- decimal = d + m/60 + s/3600; negative for S and W.
- Social networks strip EXIF; original files from cloud links/email often keep it.
- Only research what the challenge is about. Don't contact, follow or interact with real people; record sources as you go.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| exiftool | All metadata incl. GPS | `exiftool -c '%.6f' -GPS* photo.jpg` |
| OpenStreetMap / Google Maps / Street View | Look at the coordinates | paste `lat, lon` |
| Google Earth Pro | 3D/historical imagery | *Fly to* the coordinates |

### Scripts and automation

- `challenges/osint/scripts/exif_gps.py photo.jpg` (decimal GPS, time, camera, map links)
- `challenges/osint/scripts/evidence_logger.py add URL 'note' --file saved.png` (timestamped evidence log with hashes; `md` exports a table)
- forensics `stego_check.py` if the metadata looks tampered with

## Solving workflow

1. `exif_gps.py photo.jpg` (or exiftool) → decimal coordinates, time, camera.
2. Open the map link; identify the exact place (name as the challenge expects it).
3. Cross-check with the image content (visible landmarks) because GPS can be edited.
4. Log the evidence; format the answer exactly as requested.

**If that fails:**
- No GPS: thumbnails, maker notes, XMP `photoshop:City`, or move to [visual geolocation](../visual-geolocation/README.md).

## Worked example (verified in the local lab)

`temple_trip.jpg` carries GPS tags; `gazetteer.csv` stands in for a map in this offline lab.

Challenge files (`public/01/`): `README.txt`, `gazetteer.csv`, `temple_trip.jpg`

<!-- BEGIN demo-code s01 -->
_File: `challenges/osint/scripts/lab/solves/s01_exif_geolocation.py`_

```python
"""01 Photo geolocation from EXIF GPS: convert degrees/minutes/seconds to decimal, then find the place."""
import csv
import math
from common import pub, step, show, done
from PIL import Image

img = Image.open(pub("01", "temple_trip.jpg"))
gps = img.getexif().get_ifd(0x8825)
step("GPS IFD: tags 1-4 = latitude ref, latitude (d, m, s), longitude ref, longitude")
show("raw", {k: gps[k] for k in (1, 2, 3, 4)})
def dec(v, ref):
    d, m, s = (float(x) for x in v)
    return (d + m / 60 + s / 3600) * (-1 if ref in ("S", "W") else 1)
lat, lon = dec(gps[2], gps[1]), dec(gps[4], gps[3])
show("decimal", f"{lat:.5f}, {lon:.5f}")
show("map link", f"https://www.openstreetmap.org/?mlat={lat:.5f}&mlon={lon:.5f}#map=18/{lat:.5f}/{lon:.5f}")
step("Offline lab: nearest place in the gazetteer (in a real challenge: open the map link)")
def km(a, b, c, d):
    p = math.pi / 180
    h = math.sin((c - a) * p / 2) ** 2 + math.cos(a * p) * math.cos(c * p) * math.sin((d - b) * p / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))
rows = sorted((km(lat, lon, float(r["lat"]), float(r["lon"])), r["name"]) for r in csv.DictReader(open(pub("01", "gazetteer.csv"))))
for dist, name in rows[:3]:
    print(f"    {dist * 1000:8.0f} m  {name}")
place = rows[0][1]
done("FLAG{" + place.lower().replace(" ", "_") + "}")
```
<!-- END demo-code s01 -->

Output of the verified run:

<!-- BEGIN demo-output s01 -->
```text
$ python3 solves/s01_exif_geolocation.py
[*] GPS IFD: tags 1-4 = latitude ref, latitude (d, m, s), longitude ref, longitude
    raw: {1: 'N', 2: (13.0, 26.0, 28.86), 3: 'E', 4: (103.0, 51.0, 32.83)}
    decimal: 13.44135, 103.85912
    map link: https://www.openstreetmap.org/?mlat=13.44135&mlon=103.85912#map=18/13.44135/103.85912
[*] Offline lab: nearest place in the gazetteer (in a real challenge: open the map link)
          21 m  Bayon Temple
        1959 m  Phnom Bakheng
        3308 m  Ta Prohm
[+] FLAG: FLAG{bayon_temple}
```
<!-- END demo-output s01 -->

**Why it works:** the GPS IFD stores degrees/minutes/seconds as rationals; converted to decimal they fall 21 m from Bayon's listed centre, much closer than any other place.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s01 -->
_File: `challenges/osint/scripts/lab/solves/s01_exif_geolocation.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 01 Photo geolocation from a Kali terminal: exiftool -n gives decimal GPS; open the map link
# (offline lab: rank the gazetteer by distance with awk instead of a map).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/01
exiftool -GPSPosition -DateTimeOriginal -ModifyDate -Make $P/temple_trip.jpg
lat=$(exiftool -n -s3 -GPSLatitude $P/temple_trip.jpg); lon=$(exiftool -n -s3 -GPSLongitude $P/temple_trip.jpg)
echo "[*] decimal: $lat, $lon -> https://www.openstreetmap.org/?mlat=$lat&mlon=$lon#map=18/$lat/$lon"
awk -F, -v la="$lat" -v lo="$lon" 'NR>1 {
  p=3.14159265/180; dla=($2-la)*p; dlo=($3-lo)*p
  h=sin(dla/2)^2 + cos(la*p)*cos($2*p)*sin(dlo/2)^2
  printf "%8.0f m  %s\n", 12742000*atan2(sqrt(h), sqrt(1-h)), $1 }' $P/gazetteer.csv | sort -n | head -3 | tee /tmp/o01
place=$(head -1 /tmp/o01 | sed -E 's/^ *[0-9]+ m  //' | tr 'A-Z ' 'a-z_')
echo "[+] FLAG: FLAG{$place}"
```
<!-- END demo-kali s01 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s01 -->
```text
$ bash solves/s01_exif_geolocation.sh
GPS Position                    : 13 deg 26' 28.86" N, 103 deg 51' 32.83" E
Modify Date                     : 2026:02:01 07:14:09
Make                            : PhoneCam
[*] decimal: 13.44135, 103.859119444444 -> https://www.openstreetmap.org/?mlat=13.44135&mlon=103.859119444444#map=18/13.44135/103.859119444444
      21 m  Bayon Temple
    1959 m  Phnom Bakheng
    3308 m  Ta Prohm
[+] FLAG: FLAG{bayon_temple}
```
<!-- END demo-kali-output s01 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Forgetting the S/W sign.
- Swapping latitude and longitude in map URLs.
- Trusting GPS that contradicts what the photo shows.

### Advanced techniques and variations

- GPS direction (camera bearing) to find what the photo points at.
- Timestamps vs sun position (SunCalc) to verify time and place.

## Quick reference

| Clue / situation | First action |
|---|---|
| Original photo file | exif_gps.py first |
| No GPS | Visual clues → visual geolocation |
