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
