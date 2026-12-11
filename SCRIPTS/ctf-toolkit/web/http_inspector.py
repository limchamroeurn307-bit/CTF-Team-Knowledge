#!/usr/bin/env python3
"""http_inspector.py - first-look report for one URL.

Purpose
    Replace the 6-8 manual curl/devtools checks you do on every new web target:
    status + redirects, interesting headers, missing security headers, cookies
    (with flags and an attempt to decode their values), HTML comments, hidden
    inputs, forms, script sources, and anything that looks like a flag.

Usage
    python3 http_inspector.py http://target/
    python3 http_inspector.py http://target/login -X POST -d "user=a&pass=b"
    python3 http_inspector.py http://target/ -H "Cookie: session=abc" --json

Only use against systems you are authorised to test (CTF targets, your own labs).
"""
from __future__ import annotations

import argparse
import base64
import binascii
import json
import re
import sys
import urllib.parse

try:
    import requests
except ImportError:  # pragma: no cover
    sys.exit("requests is required: pip install requests")

INTERESTING_HEADERS = ["server", "x-powered-by", "via", "x-cache", "vary", "allow",
                       "access-control-allow-origin", "access-control-allow-credentials",
                       "x-debug", "x-backend", "x-flag", "location", "www-authenticate"]
SECURITY_HEADERS = ["content-security-policy", "x-frame-options", "x-content-type-options",
                    "strict-transport-security", "referrer-policy"]
FLAG_RE = re.compile(r"[A-Za-z0-9_]{2,10}\{[^{}\s]{3,100}\}")


def try_decode(value: str) -> str | None:
    """Best-effort decode of a cookie value: URL-encoding, JWT, base64/base64url, hex."""
    v = urllib.parse.unquote(value)
    if v.count(".") == 2 and v.startswith("eyJ"):
        parts = v.split(".")
        try:
            hdr = base64.urlsafe_b64decode(parts[0] + "==").decode()
            body = base64.urlsafe_b64decode(parts[1] + "==").decode()
            return f"JWT header={hdr} payload={body}"
        except (binascii.Error, UnicodeDecodeError):
            pass
    if v.startswith(".eJ") or (v.count(".") >= 2 and v.split(".")[0].startswith("eyJ")):
        return "looks like a signed Flask/itsdangerous cookie (payload before first '.')"
    for decoder in (base64.b64decode, base64.urlsafe_b64decode):
        try:
            raw = decoder(v + "=" * (-len(v) % 4))
            if raw.startswith(b"\x80") and raw[1:2] in (b"\x03", b"\x04", b"\x05"):
                return f"Python pickle (protocol {raw[1]}): possible insecure deserialization"
            if raw.startswith(b"O:") or raw.startswith(b"a:"):
                return f"PHP serialized: {raw[:120]!r}"
            txt = raw.decode()
            if txt.isprintable() and len(txt) > 2:
                return f"base64 -> {txt[:200]}"
        except (binascii.Error, ValueError, UnicodeDecodeError):
            continue
    if re.fullmatch(r"[0-9a-fA-F]+", v) and len(v) % 2 == 0 and len(v) >= 32:
        return f"hex, {len(v) // 2} bytes" + (" (multiple of 16: block-cipher output?)"
                                               if (len(v) // 2) % 16 == 0 else "")
    return None


def analyse(resp: requests.Response) -> dict:
    body = resp.text
    report = {
        "url": resp.url,
        "status": resp.status_code,
        "redirect_chain": [f"{r.status_code} {r.headers.get('Location')}" for r in resp.history],
        "length": len(resp.content),
        "content_type": resp.headers.get("Content-Type"),
        "interesting_headers": {h: resp.headers[h] for h in INTERESTING_HEADERS if h in resp.headers},
        "missing_security_headers": [h for h in SECURITY_HEADERS if h not in resp.headers],
        "cookies": [],
        "comments": [c.strip()[:200] for c in re.findall(r"<!--(.*?)-->", body, re.S)],
        "hidden_inputs": re.findall(r'<input[^>]+type=["\']?hidden[^>]*>', body, re.I),
        "forms": [],
        "scripts": re.findall(r'<script[^>]+src=["\']([^"\']+)', body, re.I),
        "flags": sorted(set(FLAG_RE.findall(body + json.dumps(dict(resp.headers))))),
    }
    for raw in resp.raw.headers.getlist("Set-Cookie") if hasattr(resp.raw, "headers") else []:
        name, _, rest = raw.partition("=")
        value = rest.split(";", 1)[0]
        flags = [f.strip() for f in rest.split(";")[1:]]
        report["cookies"].append({"name": name, "value": value[:120], "attributes": flags,
                                  "decoded": try_decode(value)})
    for m in re.finditer(r"<form([^>]*)>(.*?)</form>", body, re.S | re.I):
        attrs, inner = m.groups()
        action = re.search(r'action=["\']?([^"\'\s>]*)', attrs, re.I)
        method = re.search(r'method=["\']?(\w+)', attrs, re.I)
        names = re.findall(r'name=["\']?([^"\'\s>]+)', inner, re.I)
        report["forms"].append({"action": action.group(1) if action else "(same page)",
                                "method": (method.group(1) if method else "GET").upper(),
                                "fields": names})
    return report


def print_report(r: dict) -> None:
    print(f"== {r['url']}")
    print(f"status {r['status']}  length {r['length']}  type {r['content_type']}")
    for hop in r["redirect_chain"]:
        print(f"  redirect: {hop}")
    sections = [("interesting headers", [f"{k}: {v}" for k, v in r["interesting_headers"].items()]),
                ("missing security headers", r["missing_security_headers"]),
                ("cookies", [f"{c['name']}={c['value']}  [{'; '.join(c['attributes']) or 'no attributes'}]"
                             + (f"\n      decoded: {c['decoded']}" if c["decoded"] else "")
                             for c in r["cookies"]]),
                ("HTML comments", r["comments"]),
                ("hidden inputs", r["hidden_inputs"]),
                ("forms", [f"{f['method']} {f['action']} fields={f['fields']}" for f in r["forms"]]),
                ("scripts", r["scripts"]),
                ("FLAG-LIKE STRINGS", r["flags"])]
    for title, items in sections:
        if items:
            print(f"-- {title}")
            for it in items:
                print(f"   {it}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("-X", "--method", default="GET")
    ap.add_argument("-d", "--data", help="request body (form-encoded or raw)")
    ap.add_argument("-H", "--header", action="append", default=[], help="'Name: value' (repeatable)")
    ap.add_argument("--no-redirects", action="store_true")
    ap.add_argument("--timeout", type=float, default=10)
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    a = ap.parse_args(argv)

    if not a.url.startswith(("http://", "https://")):
        ap.error("URL must start with http:// or https://")
    headers = {}
    for h in a.header:
        if ":" not in h:
            ap.error(f"bad header {h!r}; use 'Name: value'")
        k, v = h.split(":", 1)
        headers[k.strip()] = v.strip()
    try:
        resp = requests.request(a.method, a.url, data=a.data, headers=headers,
                                allow_redirects=not a.no_redirects, timeout=a.timeout)
    except requests.RequestException as e:
        print(f"request failed: {type(e).__name__}: {e}", file=sys.stderr)
        return 2
    rep = analyse(resp)
    if a.json:
        print(json.dumps(rep, indent=2))
    else:
        print_report(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
