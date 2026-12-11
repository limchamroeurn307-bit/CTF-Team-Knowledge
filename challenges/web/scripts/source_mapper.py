#!/usr/bin/env python3
"""source_mapper.py - crawl a site (same origin only) and map what the client can see:
pages, forms, parameters, JS files, endpoints/paths mentioned in JS, comments, secrets.

Usage
    python3 source_mapper.py http://target/
    python3 source_mapper.py http://target/ --max-pages 200 --cookie "session=..."
    python3 source_mapper.py http://target/ --json > map.json

Never leaves the starting origin. Only use on authorised targets.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from urllib.parse import urljoin, urlparse, parse_qs

try:
    import requests
except ImportError:  # pragma: no cover
    sys.exit("requests is required: pip install requests")

LINK_RE = re.compile(r'(?:href|src|action)\s*=\s*["\']([^"\'#]+)', re.I)
JS_PATH_RE = re.compile(r'["\'`](/(?:api|v\d|internal|admin|graphql|auth|debug|upload)[\w\-./{}:]*)["\'`]')
JS_ANY_PATH_RE = re.compile(r'["\'`](/[a-zA-Z0-9_\-]+(?:/[a-zA-Z0-9_\-.{}:]+)+)["\'`]')
FETCH_RE = re.compile(r'(?:fetch|axios\.\w+|open)\(\s*["\'`]([^"\'`]+)')
SECRET_RES = {
    "aws_key": r"AKIA[0-9A-Z]{16}",
    "jwt": r"eyJ[\w-]{10,}\.eyJ[\w-]{10,}\.[\w-]{10,}",
    "api_key_assign": r'(?i)(api[_-]?key|secret|token|passw(or)?d)\s*[:=]\s*["\'][^"\']{6,}["\']',
    "private_key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "flag": r"[A-Za-z0-9_]{2,10}\{[^{}\s]{3,100}\}",
    "base64_blob": r'["\'][A-Za-z0-9+/]{24,}={0,2}["\']',
}
SOURCE_MAP_RE = re.compile(r"//# sourceMappingURL=(\S+)")


def same_origin(a: str, b: str) -> bool:
    pa, pb = urlparse(a), urlparse(b)
    return (pa.scheme, pa.netloc) == (pb.scheme, pb.netloc)


def crawl(start: str, max_pages: int, session: requests.Session, timeout: float):
    out = {"pages": {}, "forms": [], "params": defaultdict(set), "js": {}, "js_endpoints": set(),
           "comments": [], "secrets": [], "source_maps": [], "errors": []}
    queue, seen = [start], set()
    while queue and len(seen) < max_pages:
        url = queue.pop(0).split("#")[0]
        if url in seen or not same_origin(url, start):
            continue
        seen.add(url)
        try:
            r = session.get(url, timeout=timeout, allow_redirects=True)
        except requests.RequestException as e:
            out["errors"].append(f"{url}: {type(e).__name__}")
            continue
        ctype = r.headers.get("Content-Type", "")
        out["pages"][url] = r.status_code
        for k, v in parse_qs(urlparse(url).query).items():
            out["params"][urlparse(url).path].add(k)
        text = r.text
        is_js = "javascript" in ctype or url.endswith(".js")
        if is_js:
            eps = set(JS_PATH_RE.findall(text)) | set(FETCH_RE.findall(text)) | set(JS_ANY_PATH_RE.findall(text))
            out["js"][url] = sorted(eps)
            out["js_endpoints"] |= eps
            out["source_maps"] += [urljoin(url, m) for m in SOURCE_MAP_RE.findall(text)]
        else:
            out["comments"] += [(url, c.strip()[:200]) for c in re.findall(r"<!--(.*?)-->", text, re.S)]
            for m in re.finditer(r"<form([^>]*)>(.*?)</form>", text, re.S | re.I):
                act = re.search(r'action=["\']?([^"\'\s>]*)', m.group(1), re.I)
                meth = re.search(r'method=["\']?(\w+)', m.group(1), re.I)
                out["forms"].append({"page": url,
                                     "action": urljoin(url, act.group(1)) if act and act.group(1) else url,
                                     "method": (meth.group(1) if meth else "GET").upper(),
                                     "fields": re.findall(r'name=["\']?([^"\'\s>]+)', m.group(2))})
            for script in re.findall(r"<script[^>]*>(.*?)</script>", text, re.S | re.I):
                out["js_endpoints"] |= set(JS_PATH_RE.findall(script)) | set(FETCH_RE.findall(script))
        for name, rx in SECRET_RES.items():
            for m in re.finditer(rx, text):
                out["secrets"].append((url, name, m.group(0)[:120]))
        for link in LINK_RE.findall(text):
            nxt = urljoin(url, link.strip())
            if same_origin(nxt, start) and nxt not in seen:
                queue.append(nxt)
    out["params"] = {k: sorted(v) for k, v in out["params"].items()}
    out["js_endpoints"] = sorted(out["js_endpoints"])
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--max-pages", type=int, default=100)
    ap.add_argument("--cookie", help="Cookie header value to crawl as a logged-in user")
    ap.add_argument("--timeout", type=float, default=8)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if not a.url.startswith(("http://", "https://")):
        ap.error("URL must start with http:// or https://")
    s = requests.Session()
    if a.cookie:
        s.headers["Cookie"] = a.cookie
    m = crawl(a.url, a.max_pages, s, a.timeout)
    if a.json:
        print(json.dumps(m, indent=2, default=list))
        return 0
    print(f"== pages ({len(m['pages'])})")
    for u, st in m["pages"].items():
        print(f"  {st} {u}")
    for title, items in [("forms", [f"{f['method']} {f['action']} {f['fields']}" for f in m["forms"]]),
                         ("query parameters seen", [f"{p}: {v}" for p, v in m["params"].items()]),
                         ("endpoints referenced in JavaScript", m["js_endpoints"]),
                         ("source maps (download them: original source!)", m["source_maps"]),
                         ("HTML comments", [f"{u}: {c}" for u, c in m["comments"]]),
                         ("possible secrets", [f"{n} @ {u}: {v}" for u, n, v in m["secrets"]]),
                         ("errors", m["errors"])]:
        if items:
            print(f"== {title}")
            for it in items:
                print(f"  {it}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
