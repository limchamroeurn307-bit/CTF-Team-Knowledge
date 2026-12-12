"""09 Email OSINT: a Gravatar URL contains md5(lowercase email). Generate the company's likely addresses
from the staff list and the usual formats, hash them, and match."""
import hashlib
import json
import re
from common import pub, step, show, done, find_flag

users = json.loads(pub("09", "forum_users.json").read_text())["users"]
target = re.search(r"avatar/([0-9a-f]{32})", next(u["avatar"] for u in users if u["name"] == "nightfox")).group(1)
show("nightfox gravatar hash", target)
names = re.findall(r"^([A-Z][a-z]+) ([A-Z][a-z]+) -", pub("09", "staff.txt").read_text(), re.M)
step("Candidates: first.last, flast, firstl, first, last.first, first_last @ lotus-trading.example")
fmts = ["{f}.{l}", "{f0}{l}", "{f}{l0}", "{f}", "{l}.{f}", "{f}_{l}"]
cands = [fm.format(f=f.lower(), l=l.lower(), f0=f[0].lower(), l0=l[0].lower()) + "@lotus-trading.example" for f, l in names for fm in fmts]
show("candidates", f"{len(cands)} addresses, e.g. {cands[:3]}")
hit = next(c for c in cands if hashlib.md5(c.encode()).hexdigest() == target)
show("match", hit)
done(find_flag("FLAG{" + hit + "}"))
