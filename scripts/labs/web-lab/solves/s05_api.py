"""05 API discovery: spec files, version hints, and the undocumented version's index."""
import requests
from common import BASE, step, show, find_flag, done

step("Common spec locations")
for p in ["/openapi.json", "/swagger.json", "/api/docs", "/v2/api-docs"]:
    r = requests.get(BASE + p)
    print(f"    {p} -> {r.status_code}")
spec = requests.get(f"{BASE}/openapi.json").json()
show("documented paths", list(spec["paths"]))

step("Call every documented endpoint and read the responses for hints")
for p in spec["paths"]:
    show(p, requests.get(BASE + p).text)

status = requests.get(f"{BASE}/api/v1/status").json()
step(f"status lists versions {status['supported_versions']}; try each version root")
flag = None
for v in status["supported_versions"]:
    r = requests.get(f"{BASE}/api/{v}/")
    print(f"    /api/{v}/ -> {r.status_code}")
    if r.ok:
        show("index", r.text)
        for ep in r.json().get("endpoints", []):
            rr = requests.get(BASE + ep)
            print(f"    {ep} -> {rr.status_code}")
            flag = flag or find_flag(rr.text)
done(flag)
