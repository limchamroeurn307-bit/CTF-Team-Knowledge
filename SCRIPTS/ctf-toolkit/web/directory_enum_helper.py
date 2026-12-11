#!/usr/bin/env python3
"""directory_enum_helper.py - small, explainable content discovery (ffuf/gobuster-lite).

Why not just ffuf? Use ffuf for big wordlists. This helper adds what CTF players
usually do by hand afterwards:
  * calibrates against a random path so "soft 404s" (200 with an error page) are filtered
  * treats 401/403 as "exists" and recurses into those directories
  * tries backup/extension variants of every hit (.bak, ~, .old, .swp, .zip ...)
  * prints why each result is interesting

Usage
    python3 directory_enum_helper.py http://target/ -w words.txt
    python3 directory_enum_helper.py http://target/ -w words.txt -x .php,.bak -t 20 --depth 2
    python3 directory_enum_helper.py http://target/ --builtin       # tiny built-in list

Only run against authorised targets; respect any rate limits in the CTF rules.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import secrets
import sys
from dataclasses import dataclass

try:
    import requests
except ImportError:  # pragma: no cover
    sys.exit("requests is required: pip install requests")

BUILTIN = ["admin", "administrator", "api", "backup", "backups", "old", "dev", "test", "staging",
           "uploads", "upload", "files", "static", "config", "conf", "db", "database", "debug",
           "console", "login", "logout", "register", "dashboard", "panel", "private", "secret",
           "hidden", "internal", ".git", ".env", ".svn", ".DS_Store", "robots.txt", "sitemap.xml",
           "server-status", "phpinfo.php", "index.php", "flag", "flag.txt", "readme", "README.md",
           "swagger.json", "openapi.json", "graphql", "actuator", "wp-admin", "cgi-bin", "tmp"]
BACKUP_VARIANTS = [".bak", ".old", "~", ".swp", ".orig", ".save", ".zip", ".tar.gz", ".txt"]
REASONS = {200: "OK", 204: "empty OK", 301: "redirect (often dir without slash)", 302: "redirect",
           401: "auth required: EXISTS", 403: "forbidden: EXISTS, try files inside",
           405: "method not allowed: EXISTS, try POST", 500: "server error: input reached code"}


@dataclass
class Hit:
    url: str
    status: int
    length: int
    location: str | None


def fetch(session, url, timeout):
    try:
        r = session.get(url, allow_redirects=False, timeout=timeout)
        return Hit(url, r.status_code, len(r.content), r.headers.get("Location"))
    except requests.RequestException:
        return None


def calibrate(session, base, timeout):
    """Return (status, length) signatures of a guaranteed-missing path and directory."""
    sigs = set()
    for probe in (secrets.token_hex(6), secrets.token_hex(6) + "/", secrets.token_hex(6) + ".php"):
        h = fetch(session, base + probe, timeout)
        if h:
            sigs.add((h.status, h.length))
    return sigs


def is_noise(h: Hit, sigs, codes):
    if h.status not in codes:
        return True
    return (h.status, h.length) in sigs


def scan(base, words, exts, threads, timeout, codes, sigs, session):
    targets = []
    for w in words:
        targets.append(base + w)
        targets.append(base + w + "/")
        targets += [base + w + e for e in exts]
    hits = []
    with cf.ThreadPoolExecutor(threads) as ex:
        for h in ex.map(lambda u: fetch(session, u, timeout), targets):
            if h and not is_noise(h, sigs, codes):
                hits.append(h)
    return hits


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url", help="base URL, e.g. http://target/ (trailing slash added)")
    ap.add_argument("-w", "--wordlist")
    ap.add_argument("--builtin", action="store_true", help="use the small built-in list")
    ap.add_argument("-x", "--extensions", default="", help="comma list, e.g. .php,.txt")
    ap.add_argument("-t", "--threads", type=int, default=10)
    ap.add_argument("--depth", type=int, default=1, help="recurse into 401/403/dir hits")
    ap.add_argument("--codes", default="200,204,301,302,307,401,403,405,500")
    ap.add_argument("--no-backups", action="store_true", help="skip backup-variant pass")
    ap.add_argument("--timeout", type=float, default=5)
    a = ap.parse_args(argv)

    if not a.url.startswith(("http://", "https://")):
        ap.error("URL must start with http:// or https://")
    if not (a.wordlist or a.builtin):
        ap.error("give -w WORDLIST or --builtin")
    words = list(BUILTIN)
    if a.wordlist:
        try:
            with open(a.wordlist, encoding="utf-8", errors="ignore") as fh:
                words = [l.strip().lstrip("/") for l in fh if l.strip() and not l.startswith("#")]
        except OSError as e:
            ap.error(f"cannot read wordlist: {e}")
    exts = [e if e.startswith(".") else "." + e for e in a.extensions.split(",") if e]
    codes = {int(c) for c in a.codes.split(",")}
    base = a.url if a.url.endswith("/") else a.url + "/"
    s = requests.Session()
    s.headers["User-Agent"] = "ctf-toolkit/1.0"

    sigs = calibrate(s, base, a.timeout)
    print(f"[i] baseline for missing paths: {sorted(sigs)} (results matching these are hidden)")
    queue, seen, found = [(base, 0)], set(), []
    while queue:
        cur, depth = queue.pop(0)
        if cur in seen:
            continue
        seen.add(cur)
        print(f"[i] scanning {cur} ({len(words)} words, depth {depth})")
        for h in scan(cur, words, exts, a.threads, a.timeout, codes, sigs, s):
            found.append(h)
            loc = f" -> {h.location}" if h.location else ""
            print(f"  {h.status} {h.length:7d}  {h.url}{loc}   [{REASONS.get(h.status, '')}]")
            if h.url.endswith("/") and h.status in (200, 401, 403) and depth + 1 < a.depth:
                queue.append((h.url, depth + 1))
    if found and not a.no_backups:
        files = [h.url for h in found if not h.url.endswith("/") and h.status == 200]
        print(f"[i] backup-variant pass on {len(files)} file hit(s)")
        cands = [f + v for f in files for v in BACKUP_VARIANTS]
        cands += [f.rsplit("/", 1)[0] + "/." + f.rsplit("/", 1)[1] + ".swp" for f in files]
        with cf.ThreadPoolExecutor(a.threads) as ex:
            for h in ex.map(lambda u: fetch(s, u, a.timeout), cands):
                if h and not is_noise(h, sigs, codes):
                    print(f"  {h.status} {h.length:7d}  {h.url}   [backup copy?]")
    print(f"[i] done: {len(found)} hit(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
