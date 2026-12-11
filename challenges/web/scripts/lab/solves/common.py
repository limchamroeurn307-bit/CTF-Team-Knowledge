"""Helpers shared by the solve scripts. Solve scripts print each step so the
output can be quoted verbatim in the knowledge chapters."""
import re
import time

import requests

BASE = "http://localhost:5000"        # victim web app
ATTACKER = "http://localhost:5001"    # server the player controls
PHP = "http://localhost:5007"         # PHP victim (LFI / RFI / upload)
FLAG_RE = re.compile(r"FLAG\{[^}]+\}")


def step(msg: str):
    print(f"[*] {msg}")


def show(label: str, text, limit: int = 300):
    text = str(text).strip()
    if len(text) > limit:
        text = text[:limit] + " ...[truncated]"
    print(f"    {label}: {text}")


def find_flag(text: str):
    m = FLAG_RE.search(text or "")
    return m.group(0) if m else None


def done(flag):
    if flag:
        print(f"[+] FLAG: {flag}")
    else:
        print("[-] flag not found")
    return flag


def host_page(name: str, content: str) -> str:
    """Store a page on the attacker server and return its URL."""
    r = requests.post(f"{ATTACKER}/page/{name}", data=content.encode())
    r.raise_for_status()
    return r.json()["url"]


def attacker_log():
    return requests.get(f"{ATTACKER}/log").json()


def reset_attacker():
    requests.post(f"{ATTACKER}/reset")


def admin_bot(demo: str, url: str):
    """Ask the victim app's admin bot to visit url (like a CTF 'report to admin' button)."""
    r = requests.get(f"{BASE}/bot/visit", params={"demo": demo, "url": url}, timeout=60)
    return r.json()


def wait_for_log(pred, timeout=8.0):
    end = time.time() + timeout
    while time.time() < end:
        for entry in attacker_log():
            if pred(entry):
                return entry
        time.sleep(0.3)
    return None
