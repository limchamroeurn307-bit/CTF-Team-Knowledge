"""13 Organisation recon: collect names and roles from the website, learn the email format from any published
address, then build the target's address."""
import re
from common import pub, step, show, done, find_flag

site = pub("13", "site")
team = re.findall(r"<h3>([^<]+)</h3><p class=\"role\">([^<]+)</p>", (site / "team.html").read_text())
show("team", team)
emails = sorted({e for f in site.glob("*.html") for e in re.findall(r"[\w.+-]+@[\w.-]+\.example", f.read_text())})
show("published addresses", emails)
step("Pattern: compare each personal address with the names on the team page")
for e in emails:
    local = e.split("@")[0]
    for n, _ in team:
        f, l = n.lower().split()
        if local == f"{f}.{l}":
            print(f"    {e} = first.last ({n})")
cfo = next(n for n, r in team if "Financial" in r)
f, l = cfo.lower().split()
addr = f"{f}.{l}@lotus-trading.example"
show("CFO", f"{cfo} -> {addr}")
done(find_flag("FLAG{" + addr + "}"))
