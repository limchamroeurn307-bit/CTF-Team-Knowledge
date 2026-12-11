"""06 HTTP request/response analysis: status, headers, methods, spoofable client headers."""
import requests
from common import BASE, step, show, find_flag, done

URL = f"{BASE}/http/gate"

r = requests.get(URL)
step(f"GET -> {r.status_code}")
show("body", r.text)
show("headers", dict(r.headers))

step("'Vary: X-Forwarded-For' + message about 10.0.0.0/8 -> the app trusts XFF")
r = requests.get(URL, headers={"X-Forwarded-For": "10.0.0.5"})
step(f"GET with XFF -> {r.status_code}")
show("body", r.text)

step("OPTIONS reveals which methods the endpoint accepts")
r = requests.options(URL, headers={"X-Forwarded-For": "10.0.0.5"})
show("Allow", r.headers.get("Allow"))

step("Send the non-standard DEBUG method")
r = requests.request("DEBUG", URL, headers={"X-Forwarded-For": "10.0.0.5"})
step(f"DEBUG -> {r.status_code}")
show("body", r.text)
done(find_flag(r.text))
