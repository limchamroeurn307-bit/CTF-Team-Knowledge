"""Offline OSINT lab: a geotagged photo + a small gazetteer (stand-in for a map), and a git repo whose
history links a pseudonym to a real identity. Everything is fictional or a public landmark."""
import os
import random
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

PLACES = [("Angkor Wat", 13.4125, 103.8670), ("Bayon Temple", 13.4412, 103.8590), ("Ta Prohm", 13.4350, 103.8890),
          ("Phnom Bakheng", 13.4240, 103.8560), ("Royal Palace Phnom Penh", 11.5640, 104.9310), ("Independence Monument", 11.5560, 104.9280),
          ("Wat Phnom", 11.5760, 104.9230), ("Bokor Hill Station", 10.6260, 104.0190), ("Preah Vihear Temple", 14.3880, 104.6800),
          ("Koh Rong pier", 10.7240, 103.2410)]


def dms(v):
    d = int(abs(v)); m = int((abs(v) - d) * 60); s = round(((abs(v) - d) * 60 - m) * 60 * 100)
    return ((d, 1), (m, 1), (s, 100))


def g01(flag, out):
    r = random.Random(1)
    img = Image.new("RGB", (480, 320), (120, 150, 110))
    d = ImageDraw.Draw(img)
    for _ in range(40):
        x, y = r.randrange(480), r.randrange(320)
        d.rectangle([x, y, x + r.randrange(5, 40), y + r.randrange(5, 60)], fill=(r.randrange(80, 160),) * 3)
    lat, lon = 13.44135, 103.85912                       # a few metres from Bayon's centre
    from PIL.TiffImagePlugin import IFDRational
    gps = {1: "N", 2: tuple(IFDRational(a, b) for a, b in dms(lat)), 3: "E", 4: tuple(IFDRational(a, b) for a, b in dms(lon))}
    exif = Image.Exif()
    exif[0x010F] = "PhoneCam"
    exif[0x0132] = "2026:02:01 07:14:09"
    exif[0x8825] = gps
    img.save(out / "temple_trip.jpg", "JPEG", quality=88, exif=exif)
    (out / "gazetteer.csv").write_text("name,lat,lon\n" + "\n".join(f"{n},{a},{b}" for n, a, b in PLACES) + "\n")
    (out / "README.txt").write_text("Where was this photo taken? Flag: FLAG{place_name_in_lowercase_with_underscores}\n"
                                    "gazetteer.csv stands in for a map in this offline lab.\n")


def g02(flag, out):
    repo = out / "tool-repo"
    repo.mkdir()
    def commit(name, email, msg, fname, text, date):
        (repo / fname).write_text(text)
        env = dict(os.environ, GIT_AUTHOR_NAME=name, GIT_AUTHOR_EMAIL=email, GIT_COMMITTER_NAME=name,
                   GIT_COMMITTER_EMAIL=email, GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
        subprocess.run(["git", "-C", str(repo), "add", "."], check=True, env=env)
        subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", msg], check=True, env=env)
    subprocess.run(["git", "-C", str(repo), "init", "-q", "-b", "main"], check=True)
    commit("nightowl", "nightowl@users.noreply.example", "initial scanner", "scan.py", "print('scan')\n", "2026-01-03T22:10:00")
    commit("nightowl", "nightowl@users.noreply.example", "add ports", "scan.py", "print('scan ports')\n", "2026-01-04T23:40:00")
    commit("Dara Keo", "dara.keo.dev@mail.example", "fix typo", "README.md", "# scanner\n", "2026-01-05T08:02:00")
    commit("nightowl", "nightowl@users.noreply.example", "cleanup", "README.md", "# scanner by nightowl\n", "2026-01-05T08:15:00")
    (out / "README.txt").write_text("The tool author only signs as 'nightowl'. Who is it?\n"
                                    "Flag: FLAG{firstname_lastname} in lowercase.\n")


GENERATORS = {"01": g01, "02": g02}
