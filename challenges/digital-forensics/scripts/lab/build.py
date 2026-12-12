"""Create the forensic artifacts for each lab challenge in public/NN/ (deterministic: fixed seeds and dates)."""
import base64
import gzip
import io
import os
import random
import sqlite3
import subprocess
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw


def picture(w=320, h=200, seed=1):
    r = random.Random(seed)
    img = Image.new("RGB", (w, h), (r.randrange(60, 200), r.randrange(60, 200), r.randrange(60, 200)))
    d = ImageDraw.Draw(img)
    for _ in range(25):
        x, y = r.randrange(w), r.randrange(h)
        d.ellipse([x, y, x + r.randrange(10, 60), y + r.randrange(10, 60)], fill=tuple(r.randrange(256) for _ in range(3)))
    return img


def zip_bytes(name, data, date=(2026, 3, 14, 9, 26, 0)):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        info = zipfile.ZipInfo(name, date_time=date)
        info.compress_type = zipfile.ZIP_DEFLATED            # compressed: the flag is not visible to `strings`
        z.writestr(info, data)
    return buf.getvalue()


def g01(flag, out):
    data = bytearray(zip_bytes("notes/flag.txt", f"Recovered evidence note\n{flag}\n"))
    data[:4] = b"\x00\x00\x00\x00"                         # wiped local-header magic (PK\x03\x04)
    eocd = data.rfind(b"PK\x05\x06")
    data[eocd:eocd + 4] = b"\x00\x00\x00\x00"              # and the end-of-central-directory signature
    (out / "evidence.dat").write_bytes(bytes(data))


def g02(flag, out):
    img = picture(seed=2)
    exif = Image.Exif()
    exif[0x010F] = "LabCam"                                # Make
    exif[0x0110] = "LC-2026"                               # Model
    exif[0x013B] = "Field team"                            # Artist
    exif[0x010E] = "Harbour survey photo 17"               # ImageDescription
    exif[0x9286] = b"ASCII\x00\x00\x00" + flag.encode()     # UserComment (Exif IFD)
    exif[0x0132] = "2026:03:14 09:26:53"                   # DateTime
    img.save(out / "photo.jpg", "JPEG", quality=90, exif=exif)


def g03(flag, out):
    img = picture(seed=3).convert("RGB")
    bits = "".join(f"{b:08b}" for b in (flag + "\x00").encode())
    px = img.load()
    w, h = img.size
    for i, bit in enumerate(bits):                         # red channel LSB, row by row
        x, y = i % w, i // w
        r, g, b = px[x, y]
        px[x, y] = ((r & ~1) | int(bit), g, b)
    img.save(out / "holiday.png")


def g04(flag, out):
    buf = io.BytesIO()
    picture(seed=4).save(buf, "JPEG", quality=85)
    (out / "cat.jpg").write_bytes(buf.getvalue() + zip_bytes("secret/flag.txt", flag + "\n"))


def _tcp_session(cport, sport, client, server, request, response, seq_c=1000, seq_s=5000):
    from scapy.all import IP, TCP, Raw
    c, s = IP(src=client, dst=server), IP(src=server, dst=client)
    pk = [c / TCP(sport=cport, dport=sport, flags="S", seq=seq_c),
          s / TCP(sport=sport, dport=cport, flags="SA", seq=seq_s, ack=seq_c + 1),
          c / TCP(sport=cport, dport=sport, flags="A", seq=seq_c + 1, ack=seq_s + 1),
          c / TCP(sport=cport, dport=sport, flags="PA", seq=seq_c + 1, ack=seq_s + 1) / Raw(request)]
    sc = seq_s + 1
    for i in range(0, len(response), 1200):                # split the response over several segments
        chunk = response[i:i + 1200]
        pk.append(s / TCP(sport=sport, dport=cport, flags="PA", seq=sc, ack=seq_c + 1 + len(request)) / Raw(chunk))
        sc += len(chunk)
    pk += [c / TCP(sport=cport, dport=sport, flags="FA", seq=seq_c + 1 + len(request), ack=sc),
           s / TCP(sport=sport, dport=cport, flags="FA", seq=sc, ack=seq_c + 2 + len(request))]
    return pk


def g05(flag, out):
    from scapy.all import wrpcap
    r = random.Random(5)
    pkts = []
    pages = {"/": b"<html><body><h1>Intranet</h1><a href='/reports/q1.html'>Q1</a></body></html>",
             "/reports/q1.html": b"<html><body>Quarterly report: nothing to see.</body></html>"}
    port = 40000
    for path, body in pages.items():
        req = f"GET {path} HTTP/1.1\r\nHost: intranet.lab\r\nUser-Agent: curl/8.5\r\n\r\n".encode()
        resp = b"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nContent-Length: " + str(len(body)).encode() + b"\r\n\r\n" + body
        pkts += _tcp_session(port, 80, "10.0.0.23", "10.0.0.5", req, resp, r.randrange(10**6), r.randrange(10**6))
        port += 1
    rows = "".join(f"row {i:04d};account={r.randrange(10**6):06d};balance={r.randrange(10**5)}\n" for i in range(120))
    secret = gzip.compress(("CONFIDENTIAL backup\n" + flag + "\n" + rows).encode(), mtime=0)   # compressible text -> Huffman-coded
    req = b"GET /backup/secret.txt.gz HTTP/1.1\r\nHost: intranet.lab\r\nUser-Agent: python-requests/2.32\r\n\r\n"
    resp = (b"HTTP/1.1 200 OK\r\nContent-Type: application/gzip\r\nContent-Length: " + str(len(secret)).encode() + b"\r\n\r\n" + secret)
    pkts += _tcp_session(port, 80, "10.0.0.66", "10.0.0.5", req, resp, r.randrange(10**6), r.randrange(10**6))
    for i, p in enumerate(pkts):
        p.time = 1773480000 + i * 0.05
    wrpcap(str(out / "traffic.pcap"), pkts)


def g06(flag, out):
    from scapy.all import IP, UDP, DNS, DNSQR, wrpcap
    r = random.Random(6)
    hexed = flag.encode().hex()
    chunks = [hexed[i:i + 16] for i in range(0, len(hexed), 16)]
    names = [f"www.example.com", "updates.vendor.lab", "mail.lab"]
    pkts = []
    for i, ch in enumerate(chunks):
        for _ in range(r.randrange(1, 3)):
            pkts.append(IP(src="10.0.0.12", dst="10.0.0.53") / UDP(sport=r.randrange(20000, 60000), dport=53) /
                        DNS(rd=1, qd=DNSQR(qname=r.choice(names))))
        pkts.append(IP(src="10.0.0.99", dst="10.0.0.53") / UDP(sport=r.randrange(20000, 60000), dport=53) /
                    DNS(rd=1, qd=DNSQR(qname=f"{i:02d}-{ch}.x.badcdn.lab", qtype="TXT")))
    for i, p in enumerate(pkts):
        p.time = 1773480000 + i * 0.7
    wrpcap(str(out / "dns.pcap"), pkts)


WORDS = ["password", "letmein", "dragon", "monkey", "sunshine", "princess", "football", "shadow", "master", "qwerty123",
         "iloveyou", "trustno1", "baseball", "superman", "michael", "angkorwat", "batman", "welcome1", "hello123", "starwars"]


def g07(flag, out):
    (out / "wordlist.txt").write_text("\n".join(WORDS) + "\n")
    src = out / "flag.txt"
    src.write_text(flag + "\n")
    subprocess.run(["zip", "-q", "-j", "-P", "angkorwat", str(out / "backup.zip"), str(src)], check=True)
    src.unlink()


def g08(flag, out):
    db = out / "History"
    con = sqlite3.connect(db)
    con.executescript("""
        CREATE TABLE urls(id INTEGER PRIMARY KEY, url TEXT, title TEXT, visit_count INTEGER, last_visit_time INTEGER);
        CREATE TABLE visits(id INTEGER PRIMARY KEY, url INTEGER, visit_time INTEGER, transition INTEGER);
    """)
    token = base64.urlsafe_b64encode(flag.encode()).decode().rstrip("=")
    rows = [("https://www.google.com/search?q=how+to+hide+files", "how to hide files - Google Search", 1),
            ("https://news.lab/today", "Today's news", 3),
            (f"https://paste.lab/view?id=7f3a&note={token}", "Paste 7f3a", 1),
            ("https://mail.lab/inbox", "Inbox", 9)]
    base = 13416000000000000                                # Chrome time: microseconds since 1601-01-01
    for i, (u, t, c) in enumerate(rows, 1):
        con.execute("INSERT INTO urls VALUES (?,?,?,?,?)", (i, u, t, c, base + i * 60_000_000))
        con.execute("INSERT INTO visits VALUES (?,?,?,?)", (i, i, base + i * 60_000_000, 0))
    con.commit()
    con.close()


def g09(flag, out):
    r = random.Random(9)
    lines = []
    t = 0
    def ts():
        nonlocal t
        t += r.randrange(1, 40)
        return f"Mar 14 {9 + t // 3600:02d}:{t // 60 % 60:02d}:{t % 60:02d}"
    for _ in range(30):
        lines.append(f"{ts()} web01 sshd[{r.randrange(1000, 9999)}]: Accepted publickey for deploy from 10.0.0.{r.randrange(2, 20)} port {r.randrange(30000, 60000)} ssh2")
    for u in ["admin", "root", "test", "oracle", "ubuntu"] * 12:
        lines.append(f"{ts()} web01 sshd[{r.randrange(1000, 9999)}]: Failed password for {'invalid user ' if u in ('test', 'oracle') else ''}{u} from 203.0.113.77 port {r.randrange(30000, 60000)} ssh2")
    lines.append(f"{ts()} web01 sshd[4242]: Accepted password for ubuntu from 203.0.113.77 port 51515 ssh2")
    payload = base64.b64encode(f"echo {flag} > /tmp/.x".encode()).decode()
    lines.append(f"{ts()} web01 sudo:   ubuntu : TTY=pts/1 ; PWD=/home/ubuntu ; USER=root ; COMMAND=/bin/bash -c echo {payload} | base64 -d | sh")
    for _ in range(15):
        lines.append(f"{ts()} web01 CRON[{r.randrange(1000, 9999)}]: (root) CMD (run-parts /etc/cron.hourly)")
    (out / "auth.log").write_text("\n".join(lines) + "\n")


def g10(flag, out):
    repo = out / "repo"
    env = dict(os.environ, GIT_AUTHOR_NAME="Dev One", GIT_AUTHOR_EMAIL="dev1@lab.example", GIT_COMMITTER_NAME="Dev One",
               GIT_COMMITTER_EMAIL="dev1@lab.example", GIT_AUTHOR_DATE="2026-03-14T09:00:00", GIT_COMMITTER_DATE="2026-03-14T09:00:00")
    def git(*a):
        subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, env=env)
    repo.mkdir()
    git("init", "-q", "-b", "main")
    (repo / "app.py").write_text("print('hello')\n")
    git("add", "."); git("commit", "-q", "-m", "initial app")
    (repo / "config.env").write_text(f"DB_USER=app\nDB_PASS={flag}\n")
    git("add", "."); git("commit", "-q", "-m", "add config")
    (repo / "config.env").write_text("DB_USER=app\nDB_PASS=${DB_PASS}\n")
    git("add", "."); git("commit", "-q", "-m", "remove hard-coded password")
    (repo / "README.md").write_text("# App\n")
    git("add", "."); git("commit", "-q", "-m", "docs")


GENERATORS = {"01": g01, "02": g02, "03": g03, "04": g04, "05": g05, "06": g06, "07": g07, "08": g08, "09": g09, "10": g10}
