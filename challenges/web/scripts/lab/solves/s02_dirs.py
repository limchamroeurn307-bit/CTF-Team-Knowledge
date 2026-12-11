"""02 Directory and file discovery: small wordlist + extension list, read status codes."""
import requests
from common import BASE, step, find_flag, done

WORDS = ["admin", "backup", "old", "test", "uploads", "config", "db"]
EXTS = ["", ".bak", ".old", ".zip", ".sql", ".sql.bak", ".txt"]

step("Pass 1: directories (trailing slash)")
interesting = []
for w in WORDS:
    r = requests.get(f"{BASE}/{w}/", allow_redirects=False)
    if r.status_code != 404:
        print(f"    /{w}/  -> {r.status_code} ({len(r.content)} bytes)")
        interesting.append(w)

step("Pass 2: files inside non-404 directories (403 = exists, listing denied)")
flag = None
for d in interesting:
    for w in WORDS:
        for e in EXTS:
            path = f"/{d}/{w}{e}"
            r = requests.get(BASE + path, allow_redirects=False)
            if r.status_code != 404:
                print(f"    {path} -> {r.status_code} ({len(r.content)} bytes)")
                flag = flag or find_flag(r.text)
done(flag)
