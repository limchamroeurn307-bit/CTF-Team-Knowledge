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


# ---- types 08-15 (session 7): one fictional company, Lotus Trading (lotus-trading.example) ----
import hashlib
import io
import json
import math
from datetime import datetime, timedelta, timezone


def g08(flag, out):
    place = flag[5:-1].replace("_", " ").title().replace("Cafe", "Café")
    posts = [
        {"id": 101, "created": "2026-02-02T08:10:00Z", "text": "New city, new start!", "media": []},
        {"id": 102, "created": "2026-02-03T07:45:00Z", "text": "First shift at the new job today. Wish me luck",
         "media": [{"file": "IMG_2231.jpg", "alt_text": "Latte art on a wooden counter"}],
         "edits": [{"edited": "2026-02-03T09:02:00Z", "previous_text": f"First shift at {place} today. Wish me luck"}]},
        {"id": 103, "created": "2026-02-07T18:30:00Z", "text": "Sunset by the river", "media": [{"file": "IMG_2290.jpg", "alt_text": "River at sunset"}]},
        {"id": 104, "created": "2026-02-09T12:00:00Z", "text": "@lotus_regular thanks for the kind review!", "reply_to": "lotus_regular"},
    ]
    (out / "account_export.json").write_text(json.dumps({"platform": "Chirp (fictional)", "handle": "sokha_travels",
        "display_name": "Sokha", "bio": "Coffee, rivers and photos", "posts": posts}, indent=1, ensure_ascii=False) + "\n")
    (out / "README.txt").write_text("account_export.json: data export of a public account on a fictional platform.\n"
                                    "Where does the account owner work? Flag: FLAG{workplace_name_lowercase_with_underscores}\n")


def g09(flag, out):
    email = flag[5:-1]
    md5 = hashlib.md5(email.strip().lower().encode()).hexdigest()
    forum = {"forum": "darkmarket (lab snapshot)", "users": [
        {"name": "nightfox", "joined": "2025-11-02", "avatar": f"https://www.gravatar.com/avatar/{md5}?s=80&d=identicon"},
        {"name": "byte_monk", "joined": "2025-12-14", "avatar": "https://www.gravatar.com/avatar/" + hashlib.md5(b"monk@mail.example").hexdigest()},
        {"name": "anon42", "joined": "2026-01-20", "avatar": "/static/default.png"}]}
    (out / "forum_users.json").write_text(json.dumps(forum, indent=1) + "\n")
    (out / "staff.txt").write_text("Lotus Trading staff (from the public website):\nLina Sok - Communications\nVuthy Chea - Chief Financial Officer\n"
                                   "Sophea Chan - IT administrator\nRatana Lim - Sales\n")
    (out / "README.txt").write_text("A forum user 'nightfox' sells Lotus Trading data. Their avatar URL is a Gravatar.\n"
                                    "Company emails use the domain lotus-trading.example. Flag: FLAG{the_email_address}\n")


def g10(flag, out):
    org = flag[5:-1].upper().replace("_", "-")
    ranges = [("192.0.2.0", "192.0.2.255", 64500, "ZZ", "EXAMPLE-ACADEMIC-NET"),
              ("198.51.100.0", "198.51.100.127", 64501, "ZZ", "SAFECLOUD-HOSTING"),
              ("198.51.100.128", "198.51.100.255", 64502, "ZZ", org),
              ("203.0.113.0", "203.0.113.63", 64503, "ZZ", "METRO-FIBER-ISP"),
              ("203.0.113.64", "203.0.113.255", 64502, "ZZ", org)]
    (out / "ip2asn-lab.tsv").write_text("".join(f"{a}\t{b}\t{n}\t{c}\t{d}\n" for a, b, n, c, d in ranges))
    r = random.Random(10)
    ips = [f"198.51.100.{r.randrange(130, 250)}" for _ in range(9)] + [f"203.0.113.{r.randrange(70, 250)}" for _ in range(8)] + \
          [f"192.0.2.{r.randrange(1, 250)}" for _ in range(3)] + [f"203.0.113.{r.randrange(1, 60)}" for _ in range(2)]
    r.shuffle(ips)
    (out / "attacker_ips.txt").write_text("\n".join(ips) + "\n")
    (out / "README.txt").write_text("attacker_ips.txt: sources of a brute-force attack. ip2asn-lab.tsv: an offline IP-to-ASN table\n"
                                    "(same format as iptoasn.com's ip2asn-v4.tsv; documentation IP ranges, private ASNs).\n"
                                    "Which organisation announces most of these addresses? Flag: FLAG{org_name_lowercase_with_underscores}\n")


def _mini_pdf(info, text):
    s = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode()
    objs = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
            f"<< /Length {len(s)} >>\nstream\n".encode() + s + b"\nendstream", b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
            ("<< " + " ".join(f"/{k} ({v})" for k, v in info.items()) + " >>").encode()]
    out = b"%PDF-1.4\n"; offs = []
    for i, o in enumerate(objs, 1):
        offs.append(len(out)); out += f"{i} 0 obj\n".encode() + o + b"\nendobj\n"
    x = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode() + b"".join(f"{o:010d} 00000 n \n".encode() for o in offs)
    return out + f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R /Info 6 0 R >>\nstartxref\n{x}\n%%EOF\n".encode()


def g12(flag, out):
    user = flag[5:-1]
    docs = out / "downloads"; docs.mkdir()
    (docs / "annual_report_2025.pdf").write_bytes(_mini_pdf({"Title": "Annual report 2025", "Author": "Lotus Trading", "Creator": "Microsoft Word", "Producer": "macOS Quartz PDFContext"}, "Annual report 2025"))
    (docs / "price_list_q1.pdf").write_bytes(_mini_pdf({"Title": "Price list Q1", "Author": "Ratana Lim", "Creator": "Writer", "Producer": "LibreOffice 7.6"}, "Price list"))
    (docs / "supplier_terms.pdf").write_bytes(_mini_pdf({"Title": f"C:\\\\Users\\\\{user}\\\\Documents\\\\finance\\\\supplier_terms_v3.docx",
        "Author": "Finance", "Creator": "Microsoft Word for Microsoft 365", "Producer": "Microsoft Word for Microsoft 365"}, "Supplier terms"))
    from docx import Document
    d = Document(); d.add_paragraph("Holiday schedule 2026")
    cp = d.core_properties
    cp.author, cp.last_modified_by, cp.title = "HR", "Lina Sok", "Holiday schedule"
    cp.created = datetime(2026, 1, 5, 9, 0); cp.modified = datetime(2026, 1, 6, 10, 0)
    d.save(docs / "holidays_2026.docx")
    (out / "README.txt").write_text("downloads/: every document linked from lotus-trading.example (saved for offline analysis).\n"
                                    "What is the Windows username of the person in finance who wrote the supplier terms?\nFlag: FLAG{username}\n")


def g13(flag, out):
    site = out / "site"; site.mkdir()
    team = [("Lina Sok", "Head of Communications"), ("Vuthy Chea", "Chief Financial Officer"), ("Sophea Chan", "IT Administrator"),
            ("Ratana Lim", "Sales Manager"), ("Dara Ouk", "Chief Executive Officer")]
    (site / "team.html").write_text("<html><body><h1>Our team</h1>\n" + "\n".join(
        f'<div class="member"><h3>{n}</h3><p class="role">{r}</p></div>' for n, r in team) + "\n</body></html>\n")
    (site / "contact.html").write_text("<html><body><h1>Contact</h1><p>General: info@lotus-trading.example</p>"
                                       "<p>Press: <a href=\"mailto:lina.sok@lotus-trading.example\">lina.sok@lotus-trading.example</a></p>"
                                       "<p>Phnom Penh office, Street 2004 (lab address)</p></body></html>\n")
    (site / "careers.html").write_text("<html><body><h1>Careers</h1><p>Send your CV to Ratana: ratana.lim@lotus-trading.example</p></body></html>\n")
    (out / "README.txt").write_text("site/: offline copy of lotus-trading.example. A phishing assessment needs the CFO's email address.\n"
                                    "Flag: FLAG{email_address}\n")


def _sun(lat, lon, when):
    """NOAA solar position (good to ~0.1 degree): returns (elevation, azimuth) in degrees for a UTC datetime."""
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
    tst = (when.hour * 60 + when.minute + when.second / 60 + eqt + 4 * lon) % 1440
    ha = tst / 4 - 180 if tst / 4 >= 0 else tst / 4 + 180
    zen = math.degrees(math.acos(math.sin(math.radians(lat)) * math.sin(math.radians(dec)) + math.cos(math.radians(lat)) * math.cos(math.radians(dec)) * math.cos(math.radians(ha))))
    az = math.degrees(math.acos(((math.sin(math.radians(lat)) * math.cos(math.radians(zen))) - math.sin(math.radians(dec))) / (math.cos(math.radians(lat)) * math.sin(math.radians(zen)))))
    az = (az + 180) % 360 if ha > 0 else (540 - az) % 360
    return 90 - zen, az


def g14(flag, out):
    hhmm = flag[5:-1]                                            # local time UTC+7, e.g. 0840
    lat, lon = 11.5560, 104.9280                                 # Independence Monument, Phnom Penh
    t = datetime(2026, 3, 14, int(hhmm[:2]) - 7, int(hhmm[2:]), tzinfo=timezone.utc)
    el, az = _sun(lat, lon, t)
    pole = 3.0
    shadow = pole / math.tan(math.radians(el))
    (out / "measurements.txt").write_text(
        "Photo: street lamp next to the Independence Monument, Phnom Penh (11.5560 N, 104.9280 E).\n"
        "Date: 2026-03-14 (from the event poster in the photo). Time zone: UTC+7, no daylight saving.\n"
        f"Lamp post height: {pole:.1f} m (from the city's lighting spec).\n"
        f"Shadow length measured in the photo: {shadow:.2f} m.\n"
        f"Shadow direction: {(az + 180) % 360:.0f} degrees (clockwise from north).\n"
        "When was the photo taken? Flag: FLAG{HHMM} in local time, rounded to 10 minutes.\n")


def g15(flag, out):
    from PIL import ImageFilter
    name = flag[5:-1].replace("_", " ").title()
    r = random.Random(15)
    base = Image.new("RGB", (1200, 800), (90, 120, 160))
    d = ImageDraw.Draw(base)
    for _ in range(60):
        x, y = r.randrange(1200), r.randrange(800)
        d.ellipse([x, y, x + r.randrange(30, 160), y + r.randrange(30, 160)], fill=tuple(r.randrange(40, 230) for _ in range(3)))
    d.rectangle([0, 600, 1200, 800], fill=(60, 70, 50))
    def save(img, path, **tags):
        exif = Image.Exif()
        for k, v in tags.items():
            exif[{"artist": 0x013B, "software": 0x0131, "model": 0x0110, "datetime": 0x0132}[k]] = v
        img.save(path, "JPEG", quality=85, exif=exif)
    cand = out / "candidates"; cand.mkdir()
    save(base, cand / "photo_a.jpg", artist=name, model="X-T5", datetime="2025:11:02 06:41:10")
    save(base.crop((100, 50, 1100, 750)).resize((800, 560)), cand / "photo_b.jpg", artist="R. Meas", software="Instagram", datetime="2026:02:20 19:03:44")
    other = base.transpose(Image.FLIP_LEFT_RIGHT).filter(ImageFilter.GaussianBlur(3))
    save(other, cand / "photo_c.jpg", artist="Unknown", datetime="2026:03:13 10:00:00")
    base.crop((100, 50, 1100, 750)).resize((500, 350)).save(out / "viral.jpg", "JPEG", quality=60)
    (out / "README.txt").write_text("viral.jpg is shared with the caption 'taken yesterday at the protest'. candidates/: copies found by\n"
                                    "reverse image search (saved offline). Who took the original photo? Flag: FLAG{firstname_lastname}\n")


GENERATORS.update({"08": g08, "09": g09, "10": g10, "12": g12, "13": g13, "14": g14, "15": g15})
