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
