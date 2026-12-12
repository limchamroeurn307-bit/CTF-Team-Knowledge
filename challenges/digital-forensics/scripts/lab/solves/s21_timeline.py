"""21 Timeline: fls -m builds a bodyfile of every file's MAC times, mactime sorts it; filter the intruder's
window, then read the files in time order (icat by inode)."""
import csv
import io
from common import pub, sh, step, show, done, find_flag

img = pub("21", "server.img")
body = sh(f"fls -r -m / {img}")
show("bodyfile lines", len(body.splitlines()))
step("mactime -d (CSV), UTC, only 2026-03-14 02:10 - 02:20")
tl = sh(f"fls -r -m / {img} | mactime -b - -d -y -z UTC 2026-03-14T02:10:00..2026-03-14T02:20:00 2>/dev/null")   # newer Perl prints deprecation warnings
rows = [r for r in csv.DictReader(io.StringIO(tl)) if r["Type"].startswith("m") and r["Mode"].startswith("r")]
out = ""
for r in rows:
    piece = sh(f"icat {img} {r['Meta'].split('-')[0]}")
    out += piece
    print(f"    {r['Date']}  inode {r['Meta']:4} {r['File Name']:24} {piece!r}")
show("joined in time order", out)
done(find_flag(out))
