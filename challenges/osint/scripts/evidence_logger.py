#!/usr/bin/env python3
"""evidence_logger.py - keep an OSINT evidence log while you investigate (for verification and writeups).

    python3 evidence_logger.py add "https://example.org/page" "username nightowl appears in footer"
    python3 evidence_logger.py add "https://example.org/p.jpg" "photo of the bridge" --file saved/p.jpg --tag geo
    python3 evidence_logger.py list
    python3 evidence_logger.py md > evidence.md          # Markdown table for the writeup

Each entry: UTC time, source URL, note, tags, and the SHA-256 of a saved copy (if --file is given),
so findings stay checkable after pages change. Log file: ./evidence_log.csv (or --log PATH).
Record what you saw, not what you assume: write conclusions as notes with "HYP:" if unconfirmed.
"""
import argparse
import csv
import hashlib
import sys
from datetime import datetime, timezone
from pathlib import Path

FIELDS = ["n", "utc", "source", "note", "tags", "file", "sha256"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--log", default="evidence_log.csv")
    sub = ap.add_subparsers(dest="cmd", required=True)
    add = sub.add_parser("add")
    add.add_argument("source")
    add.add_argument("note")
    add.add_argument("--file")
    add.add_argument("--tag", action="append", default=[])
    sub.add_parser("list")
    sub.add_parser("md")
    a = ap.parse_args()
    log = Path(a.log)
    rows = list(csv.DictReader(log.open())) if log.exists() else []
    if a.cmd == "add":
        digest = hashlib.sha256(Path(a.file).read_bytes()).hexdigest() if a.file else ""
        row = {"n": str(len(rows) + 1), "utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ"),
               "source": a.source, "note": a.note, "tags": ",".join(a.tag), "file": a.file or "", "sha256": digest}
        new = not log.exists()
        with log.open("a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            if new:
                w.writeheader()
            w.writerow(row)
        print(f"#{row['n']} logged{' (sha256 ' + digest[:12] + '…)' if digest else ''}")
    elif a.cmd == "list":
        for r in rows:
            print(f"#{r['n']} {r['utc']} [{r['tags']}] {r['source']}\n    {r['note']}" + (f"\n    file {r['file']} sha256 {r['sha256'][:16]}…" if r["file"] else ""))
    else:
        out = sys.stdout
        out.write("| # | Time (UTC) | Source | Note | Tags | Saved copy (SHA-256) |\n|---|---|---|---|---|---|\n")
        for r in rows:
            out.write(f"| {r['n']} | {r['utc']} | {r['source']} | {r['note'].replace('|', '/')} | {r['tags']} | "
                      f"{(r['file'] + ' `' + r['sha256'][:16] + '`') if r['file'] else ''} |\n")


if __name__ == "__main__":
    main()
