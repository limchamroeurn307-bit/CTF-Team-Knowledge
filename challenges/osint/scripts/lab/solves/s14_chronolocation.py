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
