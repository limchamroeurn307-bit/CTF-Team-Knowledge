#!/usr/bin/env python3
"""response_analyzer.py - send a list of payloads into one parameter and show how each
response DIFFERS from a baseline (status, length, words, time, reflections, errors).

This is the core of manual injection testing: you rarely see a flag directly, you see
that payload X changes the response while payload Y doesn't.

Usage
    python3 response_analyzer.py "http://t/item?id=FUZZ" -p "1" -p "1'" -p "1 AND 1=2"
    python3 response_analyzer.py "http://t/search" -X POST -d "q=FUZZ" -P payloads.txt
    python3 response_analyzer.py "http://t/api" -X POST --json-body '{"user":"FUZZ"}' -P list.txt

The literal string FUZZ marks the injection point (URL, -d body, --json-body, or a -H value).
Only run against authorised targets.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
import time
import urllib.parse

try:
    import requests
except ImportError:  # pragma: no cover
    sys.exit("requests is required: pip install requests")

ERROR_SIGS = {
    "SQL": r"SQL syntax|sqlite3?\.|SQLITE_ERROR|unrecognized token|ORA-\d{5}|PostgreSQL|"
           r"psycopg2|unterminated quoted string|mysql_fetch|syntax error at or near",
    "template": r"jinja2|TemplateSyntaxError|Twig_Error|freemarker|Smarty",
    "path": r"No such file or directory|failed to open stream|include\(|FileNotFoundError",
    "xml": r"XMLSyntaxError|DOCTYPE|xmlParseEntityRef|SAXParseException",
    "python": r"Traceback \(most recent call last\)",
    "php": r"<b>(Warning|Fatal error|Notice)</b>:",
    "nosql": r"MongoError|CastError|\$where|BSON",
}


def build(args, payload):
    enc = urllib.parse.quote(payload, safe="") if args.encode else payload
    url = args.url.replace("FUZZ", enc)
    data = args.data.replace("FUZZ", enc) if args.data else None
    jbody = None
    if args.json_body:
        jbody = json.loads(args.json_body.replace('"FUZZ"', json.dumps(payload)))
    headers = {}
    for h in args.header:
        k, v = h.split(":", 1)
        headers[k.strip()] = v.strip().replace("FUZZ", payload)
    return url, data, jbody, headers


def send(args, payload):
    url, data, jbody, headers = build(args, payload)
    t0 = time.perf_counter()
    try:
        r = requests.request(args.method, url, data=data, json=jbody, headers=headers,
                             timeout=args.timeout, allow_redirects=False)
    except requests.Timeout:
        return {"payload": payload, "status": "TIMEOUT", "len": 0, "words": 0,
                "time": time.perf_counter() - t0, "errors": [], "reflected": False, "body": ""}
    except requests.RequestException as e:
        return {"payload": payload, "status": type(e).__name__, "len": 0, "words": 0,
                "time": time.perf_counter() - t0, "errors": [], "reflected": False, "body": ""}
    body = r.text
    return {"payload": payload, "status": r.status_code, "len": len(r.content),
            "words": len(body.split()), "time": time.perf_counter() - t0,
            "errors": [k for k, rx in ERROR_SIGS.items() if re.search(rx, body, re.I)],
            "reflected": payload in body and len(payload) > 2, "body": body}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("-X", "--method", default="GET")
    ap.add_argument("-d", "--data")
    ap.add_argument("--json-body", help='JSON with "FUZZ" as a string value placeholder')
    ap.add_argument("-H", "--header", action="append", default=[])
    ap.add_argument("-p", "--payload", action="append", default=[])
    ap.add_argument("-P", "--payload-file")
    ap.add_argument("--baseline", default=None, help="baseline payload (default: first payload)")
    ap.add_argument("--repeat", type=int, default=3, help="baseline repeats to measure timing noise")
    ap.add_argument("--no-encode", dest="encode", action="store_false",
                    help="do not URL-encode payloads in URL/body")
    ap.add_argument("--timeout", type=float, default=10)
    ap.add_argument("--show-body", type=int, default=0, metavar="N",
                    help="print first N chars of each differing body")
    a = ap.parse_args(argv)

    if "FUZZ" not in (a.url + (a.data or "") + (a.json_body or "") + "".join(a.header)):
        ap.error("put FUZZ where the payload goes")
    payloads = list(a.payload)
    if a.payload_file:
        try:
            with open(a.payload_file, encoding="utf-8", errors="ignore") as fh:
                payloads += [l.rstrip("\n") for l in fh if l.strip()]
        except OSError as e:
            ap.error(str(e))
    if not payloads:
        ap.error("give payloads with -p or -P")

    base_p = a.baseline if a.baseline is not None else payloads[0]
    base_runs = [send(a, base_p) for _ in range(max(1, a.repeat))]
    base = base_runs[0]
    times = [b["time"] for b in base_runs]
    t_mean = statistics.mean(times)
    t_sd = statistics.pstdev(times) if len(times) > 1 else 0.05
    print(f"baseline {base_p!r}: status={base['status']} len={base['len']} words={base['words']} "
          f"time={t_mean:.3f}s±{t_sd:.3f}")
    print(f"{'status':>7} {'len':>7} {'Δlen':>6} {'words':>6} {'time':>7}  flags   payload")
    for p in payloads:
        r = send(a, p)
        marks = []
        if r["status"] != base["status"]:
            marks.append("STATUS")
        if abs(r["len"] - base["len"]) > 0:
            marks.append("LEN")
        if r["time"] > t_mean + max(5 * t_sd, 1.0):
            marks.append("SLOW")
        if r["errors"]:
            marks.append("ERR:" + "/".join(r["errors"]))
        if r["reflected"]:
            marks.append("REFL")
        print(f"{str(r['status']):>7} {r['len']:>7} {r['len'] - base['len']:>+6} {r['words']:>6} "
              f"{r['time']:>6.2f}s  {','.join(marks) or '-':<7} {p!r}")
        if a.show_body and marks:
            print("        " + r["body"][: a.show_body].replace("\n", " "))
    return 0


if __name__ == "__main__":
    sys.exit(main())
