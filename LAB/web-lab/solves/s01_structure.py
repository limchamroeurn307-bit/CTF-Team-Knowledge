"""01 Website structure discovery: read the files every site publishes about itself."""
import requests
from common import BASE, step, show, find_flag, done

step("GET /robots.txt  (paths the owner asked crawlers to skip)")
robots = requests.get(f"{BASE}/robots.txt").text
show("robots.txt", robots)

disallowed = [ln.split(":", 1)[1].strip() for ln in robots.splitlines()
              if ln.lower().startswith("disallow:")]
step(f"Disallowed paths: {disallowed}")

step("GET /sitemap.xml and /.well-known/security.txt for more paths")
show("sitemap", requests.get(f"{BASE}/sitemap.xml").text)
show("security.txt", requests.get(f"{BASE}/.well-known/security.txt").text)

flag = None
for path in disallowed:
    r = requests.get(BASE + path)
    step(f"GET {path} -> {r.status_code}")
    flag = flag or find_flag(r.text)
done(flag)
