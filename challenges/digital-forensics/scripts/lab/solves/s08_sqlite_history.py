"""08 Browser artifacts: query Chrome's History (SQLite) for URLs, titles and visit times."""
import base64
import sqlite3
from datetime import datetime, timedelta
from common import pub, workdir, copy, step, show, done, find_flag

w = workdir()
db = copy(pub("08", "History"), w)             # never open the original evidence: browsers lock/modify it
con = sqlite3.connect(db)
step("Tables in the database")
show("tables", [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")])
step("URLs with readable timestamps (Chrome time = microseconds since 1601-01-01 UTC)")
rows = con.execute("SELECT url, title, visit_count, last_visit_time FROM urls ORDER BY last_visit_time").fetchall()
for url, title, count, t in rows:
    when = datetime(1601, 1, 1) + timedelta(microseconds=t)
    print(f"    {when:%Y-%m-%d %H:%M:%S}  x{count}  {title[:30]:30} {url}")
step("One URL carries a base64url parameter")
note = next(u for u, *_ in rows if "note=" in u).split("note=")[1]
dec = base64.urlsafe_b64decode(note + "=" * (-len(note) % 4))
show("decoded note", dec)
done(find_flag(dec))
