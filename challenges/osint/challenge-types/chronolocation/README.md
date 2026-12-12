# Chronolocation (when was it taken?)

> **Category:** OSINT · Geolocation · **Difficulty:** Intermediate · **Owner:** all · **Lab demo:** `solves/s14_chronolocation.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Visual geolocation](../visual-geolocation/README.md) · [Photo geolocation from metadata (EXIF GPS)](../image-geolocation-exif/README.md) · [Source verification (finding the original)](../source-verification/README.md)
> **Practice first:** exercise O14 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Shadows encode the sun's position, which depends only on place, date and time. With a known location and date, shadow length and direction give the time of day.
- **Objective:** Turn shadow measurements into solar elevation and azimuth, then find the time when the sun was there.
- **Concepts:** Solar elevation/azimuth, shadow = height / tan(elevation), shadow points away from the sun, time zones.
- **Typical difficulty:** Intermediate.

## Recognition

- 'When was this photo taken?' with visible shadows and a known place.
- Verification tasks: does the claimed time fit the light?

## Prerequisites

- elevation = atan(object height / shadow length); azimuth = shadow direction + 180°.
- Know the location and at least the date (or a date range).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| SunCalc.org / suncalc.net | Interactive sun position and shadow lines on a map | set place, date, drag the time |
| NOAA solar calculator | Reference equations | gml.noaa.gov/grad/solcalc |
| Python (pvlib or the NOAA formulas) | Search all minutes of a day | see the worked example |

### Scripts and automation

- `challenges/osint/scripts/evidence_logger.py add URL 'note' --file saved.png` (timestamped evidence log with hashes; `md` exports a table)

## Solving workflow

1. Fix the location (geolocation first) and the date range.
2. Measure a vertical object and its shadow (ratio, direction from the map).
3. Compute elevation/azimuth; find matching times with a calculator or script.
4. Check with other clues (opening hours, traffic, weather records).

**If that fails:**
- No height known → use the shadow direction only (azimuth) to narrow the time.
- Unknown date → two shadows at different times, or seasonal clues.

## Worked example (verified in the local lab)

`measurements.txt`: a lamp post of known height near a known monument, its shadow length and direction, and the date.

Challenge files (`public/14/`): `measurements.txt`

<!-- BEGIN demo-code s14 -->
_File: `challenges/osint/scripts/lab/solves/s14_chronolocation.py`_

```python
"""14 Chronolocation: shadow length and direction give the sun's elevation and azimuth. Compute the sun's
position for that place and date every minute (NOAA solar equations) and keep the best match."""
import math
import re
from datetime import datetime, timedelta, timezone
from common import pub, step, show, done, find_flag


def sun(lat, lon, when):
    jd = when.timestamp() / 86400 + 2440587.5; jc = (jd - 2451545) / 36525
    L0 = (280.46646 + jc * (36000.76983 + jc * 0.0003032)) % 360
    M = 357.52911 + jc * (35999.05029 - 0.0001537 * jc); e = 0.016708634 - jc * (0.000042037 + 0.0000001267 * jc)
    C = math.sin(math.radians(M)) * (1.914602 - jc * (0.004817 + 0.000014 * jc)) + math.sin(math.radians(2 * M)) * (0.019993 - 0.000101 * jc) + math.sin(math.radians(3 * M)) * 0.000289
    lam = L0 + C - 0.00569 - 0.00478 * math.sin(math.radians(125.04 - 1934.136 * jc))
    eps = 23 + (26 + (21.448 - jc * (46.815 + jc * (0.00059 - jc * 0.001813))) / 60) / 60 + 0.00256 * math.cos(math.radians(125.04 - 1934.136 * jc))
    dec = math.degrees(math.asin(math.sin(math.radians(eps)) * math.sin(math.radians(lam))))
    y = math.tan(math.radians(eps / 2)) ** 2
    eqt = 4 * math.degrees(y * math.sin(2 * math.radians(L0)) - 2 * e * math.sin(math.radians(M)) + 4 * e * y * math.sin(math.radians(M)) * math.cos(2 * math.radians(L0))
                           - 0.5 * y * y * math.sin(4 * math.radians(L0)) - 1.25 * e * e * math.sin(2 * math.radians(M)))
    tst = (when.hour * 60 + when.minute + eqt + 4 * lon) % 1440
    ha = tst / 4 - 180
    zen = math.degrees(math.acos(math.sin(math.radians(lat)) * math.sin(math.radians(dec)) + math.cos(math.radians(lat)) * math.cos(math.radians(dec)) * math.cos(math.radians(ha))))
    az = math.degrees(math.acos(((math.sin(math.radians(lat)) * math.cos(math.radians(zen))) - math.sin(math.radians(dec))) / (math.cos(math.radians(lat)) * math.sin(math.radians(zen)))))
    return 90 - zen, ((az + 180) % 360 if ha > 0 else (540 - az) % 360)


txt = pub("14", "measurements.txt").read_text()
lat, lon = map(float, re.search(r"\(([\d.]+) N, ([\d.]+) E\)", txt).groups())
h = float(re.search(r"height: ([\d.]+) m", txt).group(1)); s = float(re.search(r"length measured in the photo: ([\d.]+) m", txt).group(1))
sdir = float(re.search(r"direction: (\d+) degrees", txt).group(1))
el, az = math.degrees(math.atan(h / s)), (sdir + 180) % 360
show("sun from the shadow", f"elevation {el:.1f} deg, azimuth {az:.0f} deg (the shadow points away from the sun)")
step("Scan 2026-03-14 05:00-19:00 local (UTC+7) minute by minute")
best = min((abs(sun(lat, lon, t)[0] - el) + abs(sun(lat, lon, t)[1] - az) / 4, t)
           for t in (datetime(2026, 3, 13, 22, 0, tzinfo=timezone.utc) + timedelta(minutes=m) for m in range(14 * 60)))
local = best[1] + timedelta(hours=7)
e2, a2 = sun(lat, lon, best[1])
show("best match", f"{local:%H:%M} local: elevation {e2:.1f}, azimuth {a2:.0f}")
r10 = (local + timedelta(minutes=5)).replace(minute=((local + timedelta(minutes=5)).minute // 10) * 10)
show("rounded to 10 minutes", f"{r10:%H%M}")
done(find_flag("FLAG{" + f"{r10:%H%M}" + "}"))
```
<!-- END demo-code s14 -->

Output of the verified run:

<!-- BEGIN demo-output s14 -->
```text
$ python3 solves/s14_chronolocation.py
sun from the shadow: elevation 36.1 deg, azimuth 102 deg (the shadow points away from the sun)
[*] Scan 2026-03-14 05:00-19:00 local (UTC+7) minute by minute
    best match: 08:40 local: elevation 36.0, azimuth 102
    rounded to 10 minutes: 0840
[+] FLAG: FLAG{0840}
```
<!-- END demo-output s14 -->

**Why it works:** the shadow gives a solar elevation of about 36° in the east-south-east; on that date at that place the sun is there at about 08:40 local time.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s14 -->
_File: `challenges/osint/scripts/lab/solves/s14_chronolocation.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 14 Chronolocation from a Kali terminal: grep the measurements, awk turns the shadow into the sun's elevation
# and azimuth, and a short python script (NOAA solar equations; SunCalc.org does the same in a browser) finds
# the minute when the sun stood there.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
M=../public/14/measurements.txt
read -r h s d < <(grep -oP 'height: \K[\d.]+|measured in the photo: \K[\d.]+|direction: \K\d+' $M | paste -sd' ')        # paste adds the final newline read needs under set -e
read -r el az < <(awk -v h=$h -v s=$s -v d=$d 'BEGIN { printf "%.2f %d\n", atan2(h, s) * 180 / 3.14159265, (d + 180) % 360 }')
echo "[*] pole ${h} m, shadow ${s} m toward ${d} deg -> sun elevation $el deg, azimuth $az deg"
python3 - $el $az <<'PY' | tee /tmp/o14
import math, sys
from datetime import datetime, timedelta, timezone
def sun(lat, lon, when):
    jd = when.timestamp() / 86400 + 2440587.5; jc = (jd - 2451545) / 36525
    L0 = (280.46646 + jc * (36000.76983 + jc * 0.0003032)) % 360
    M = 357.52911 + jc * (35999.05029 - 0.0001537 * jc); e = 0.016708634 - jc * (0.000042037 + 0.0000001267 * jc)
    C = math.sin(math.radians(M)) * (1.914602 - jc * (0.004817 + 0.000014 * jc)) + math.sin(math.radians(2 * M)) * (0.019993 - 0.000101 * jc) + math.sin(math.radians(3 * M)) * 0.000289
    lam = L0 + C - 0.00569 - 0.00478 * math.sin(math.radians(125.04 - 1934.136 * jc))
    eps = 23 + (26 + (21.448 - jc * (46.815 + jc * (0.00059 - jc * 0.001813))) / 60) / 60 + 0.00256 * math.cos(math.radians(125.04 - 1934.136 * jc))
    dec = math.degrees(math.asin(math.sin(math.radians(eps)) * math.sin(math.radians(lam))))
    y = math.tan(math.radians(eps / 2)) ** 2
    eqt = 4 * math.degrees(y * math.sin(2 * math.radians(L0)) - 2 * e * math.sin(math.radians(M)) + 4 * e * y * math.sin(math.radians(M)) * math.cos(2 * math.radians(L0))
                           - 0.5 * y * y * math.sin(4 * math.radians(L0)) - 1.25 * e * e * math.sin(2 * math.radians(M)))
    tst = (when.hour * 60 + when.minute + eqt + 4 * lon) % 1440
    ha = tst / 4 - 180
    zen = math.degrees(math.acos(math.sin(math.radians(lat)) * math.sin(math.radians(dec)) + math.cos(math.radians(lat)) * math.cos(math.radians(dec)) * math.cos(math.radians(ha))))
    az = math.degrees(math.acos(((math.sin(math.radians(lat)) * math.cos(math.radians(zen))) - math.sin(math.radians(dec))) / (math.cos(math.radians(lat)) * math.sin(math.radians(zen)))))
    return 90 - zen, ((az + 180) % 360 if ha > 0 else (540 - az) % 360)


el, az = map(float, sys.argv[1:])
best = min((abs(sun(11.556, 104.928, t)[0] - el) + abs(sun(11.556, 104.928, t)[1] - az) / 4, t)
           for t in (datetime(2026, 3, 13, 22, tzinfo=timezone.utc) + timedelta(minutes=m) for m in range(840)))
loc = best[1] + timedelta(hours=7)
r = loc + timedelta(minutes=5)
print(f"best minute {loc:%H:%M} local -> {r.hour:02d}{r.minute // 10 * 10:02d}")
PY
echo "[+] FLAG: FLAG{$(grep -oP '> \K\d{4}' /tmp/o14)}"
```
<!-- END demo-kali s14 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s14 -->
```text
$ bash solves/s14_chronolocation.sh
[*] pole 3.0 m, shadow 4.12 m toward 282 deg -> sun elevation 36.06 deg, azimuth 102 deg
best minute 08:40 local -> 0840
[+] FLAG: FLAG{0840}
```
<!-- END demo-kali-output s14 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Forgetting the shadow points away from the sun (azimuth + 180°).
- Mixing up local time, UTC and daylight saving.

### Advanced techniques and variations

- Moon position for night photos.
- Satellite imagery dates (Sentinel) and weather archives to confirm.

## Quick reference

| Clue / situation | First action |
|---|---|
| Shadow + place + date | Sun position search (SunCalc) |
