#!/usr/bin/env python3
"""strings_analyzer.py - `strings`, but sorted into categories you care about in a CTF.

Extracts ASCII and UTF-16LE strings (min length 4 by default, like GNU strings) and buckets them:
URLs, IPs, emails, file paths, base64-looking, hex-looking, format strings (%s %n),
crypto/hash names, suspicious API calls, compiler/language fingerprints, flag-like.

Usage
    python3 strings_analyzer.py chall
    python3 strings_analyzer.py chall -n 6 --show all
    python3 strings_analyzer.py memdump.raw --only urls,flags
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

CATEGORIES = {
    "flags": r"[A-Za-z0-9_]{2,12}\{[^{}\s]{3,120}\}",
    "urls": r"(?:https?|ftp|wss?)://[^\s'\"<>]+",
    "ips": r"\b(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?\b",
    "emails": r"\b[\w.+-]+@[\w-]+\.[\w.]+\b",
    "paths": r"(?:/(?:etc|tmp|home|var|proc|dev|usr|bin|flag)[\w/.\-]*|[A-Za-z]:\\[\w\\. -]+)",
    "base64": r"^[A-Za-z0-9+/]{16,}={0,2}$",
    "hex": r"^(?:0x)?[0-9a-fA-F]{16,}$",
    "format_strings": r"%[0-9$.*-]*[sdxnpcu]",
    "crypto": r"(?i)\b(?:aes|rsa|des|rc4|xor|sha\d*|md5|hmac|chacha|salsa|curve25519|"
              r"BEGIN [A-Z ]*KEY|EVP_|mbedtls|crypt)\b",
    "dangerous_calls": r"\b(?:system|execve?|popen|gets|strcpy|strcat|sprintf|scanf|memcpy|"
                       r"mprotect|mmap|ptrace|VirtualAlloc|WriteProcessMemory|CreateRemoteThread|"
                       r"IsDebuggerPresent|LoadLibrary|GetProcAddress|WinExec|ShellExecute)\b",
    "fingerprints": r"(?:GCC: \(|rustc|/rustc/|go\.buildid|Go build ID|runtime\.main|"
                    r"PyInstaller|pyi_|_MEIPASS|\.NETFramework|mscoree\.dll|UPX!|"
                    r"Nim|Delphi|AutoIt|Electron|node_modules|emscripten)",
    "passwords": r"(?i)(?:pass(?:word)?|secret|token|api[_-]?key|key)\s*[:=]\s*\S+",
}


def extract(data: bytes, n: int):
    ascii_re = re.compile(rb"[\x20-\x7e]{%d,}" % n)
    utf16_re = re.compile(rb"(?:[\x20-\x7e]\x00){%d,}" % n)
    out = [(m.start(), m.group().decode()) for m in ascii_re.finditer(data)]
    out += [(m.start(), m.group().decode("utf-16-le")) for m in utf16_re.finditer(data)]
    return sorted(out)


def categorise(strings):
    cats = defaultdict(list)
    for off, s in strings:
        for name, rx in CATEGORIES.items():
            if re.search(rx, s):
                cats[name].append((off, s))
    return cats


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("-n", "--min-len", type=int, default=4, help="same default as GNU strings")
    ap.add_argument("--only", help="comma list of categories, e.g. urls,flags")
    ap.add_argument("--show", choices=["cats", "all"], default="cats",
                    help="'all' also prints every string with its offset")
    ap.add_argument("--limit", type=int, default=25, help="max lines per category")
    a = ap.parse_args(argv)
    p = Path(a.file)
    if not p.is_file():
        ap.error(f"not a file: {p}")
    data = p.read_bytes()
    strs = extract(data, a.min_len)
    print(f"[i] {len(strs)} strings (min length {a.min_len}) from {len(data)} bytes")
    cats = categorise(strs)
    wanted = a.only.split(",") if a.only else list(CATEGORIES)
    for name in wanted:
        if name not in CATEGORIES:
            print(f"unknown category {name}; choose from {list(CATEGORIES)}", file=sys.stderr)
            return 2
        items = cats.get(name, [])
        if items:
            print(f"== {name} ({len(items)})")
            for off, s in items[: a.limit]:
                print(f"  {off:#010x}  {s[:160]}")
            if len(items) > a.limit:
                print(f"  ... {len(items) - a.limit} more")
    if a.show == "all":
        print("== all strings")
        for off, s in strs:
            print(f"  {off:#010x}  {s[:160]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
