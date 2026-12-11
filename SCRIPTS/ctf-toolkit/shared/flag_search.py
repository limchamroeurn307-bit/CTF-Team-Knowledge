#!/usr/bin/env python3
"""flag_search.py - find a flag that may be hidden in plain, encoded or transformed form.

Searches files (recursively) or stdin for the flag prefix as:
  plain text, UTF-16LE/BE, reversed, base64 (all 3 alignments), base32, hex, ROT13,
  ROT-N (any Caesar shift), single-byte XOR (all 255 keys), and URL-encoding.

Usage
    python3 flag_search.py dump.bin                      # default prefixes FLAG/flag/CTF
    python3 flag_search.py -p picoCTF -p AUCC extracted/ -r
    strings -a memdump | python3 flag_search.py -p HTB -
    python3 flag_search.py traffic.pcap --xor           # also brute single-byte XOR (slower)

Reports the transformation and byte offset for every hit.
"""
from __future__ import annotations

import argparse
import base64
import binascii
import codecs
import re
import sys
from pathlib import Path

DEFAULT_PREFIXES = ["FLAG{", "flag{", "CTF{", "ctf{"]


def b64_forms(prefix: bytes):
    """The base64 of `prefix` looks different depending on its offset mod 3."""
    out = []
    for pad in range(3):
        enc = base64.b64encode(b"\x00" * pad + prefix)
        skip = (pad * 4 + 2) // 3                     # chars influenced by the padding bytes
        core = enc[skip:len(enc) - 3]                 # drop chars influenced by what follows
        if len(core) >= 4:
            out.append(core)
    return out


def caesar(data: bytes, n: int) -> bytes:
    res = bytearray(data)
    for i, c in enumerate(res):
        if 65 <= c <= 90:
            res[i] = (c - 65 + n) % 26 + 65
        elif 97 <= c <= 122:
            res[i] = (c - 97 + n) % 26 + 97
    return bytes(res)


def grab(data: bytes, at: int, maxlen=120) -> str:
    end = data.find(b"}", at)
    end = end + 1 if 0 <= end - at < maxlen else at + 40
    return data[at:end].decode(errors="replace")


def search(data: bytes, prefixes: list[str], xor: bool):
    hits = []
    for p in prefixes:
        pb = p.encode()
        for name, needle in [("plain", pb), ("utf16le", p.encode("utf-16-le")),
                             ("utf16be", p.encode("utf-16-be")), ("reversed", pb[::-1]),
                             ("hex", pb.hex().encode()), ("HEX", pb.hex().upper().encode()),
                             ("url", "".join(f"%{b:02x}" for b in pb).encode())]:
            for m in re.finditer(re.escape(needle), data):
                if name == "plain":
                    show = grab(data, m.start())
                elif name.startswith("utf16"):
                    enc = "utf-16-le" if name == "utf16le" else "utf-16-be"
                    raw = data[m.start():m.start() + 240]
                    raw = raw[:len(raw) - len(raw) % 2]
                    txt = raw.decode(enc, errors="replace")
                    show = txt[:txt.find("}") + 1] if "}" in txt else txt[:60]
                else:
                    show = data[m.start():m.start() + 80].decode(errors="replace")
                hits.append((m.start(), name, show))
        for form in b64_forms(pb):
            for m in re.finditer(re.escape(form), data):
                # grow the hit to the whole base64 run, then try all 4 alignments
                B64 = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/="
                lo, hi = m.start(), m.end()
                while lo > 0 and data[lo - 1] in B64 and m.start() - lo < 400:
                    lo -= 1
                while hi < len(data) and data[hi] in B64 and hi - m.end() < 400:
                    hi += 1
                w = data[lo:hi].rstrip(b"=")
                dec = ""
                for cut in range(4):
                    chunk = w[cut:]
                    chunk = chunk[:len(chunk) - len(chunk) % 4]
                    try:
                        d = base64.b64decode(chunk)
                    except binascii.Error:
                        continue
                    if pb in d:
                        dec = grab(d, d.find(pb))
                        break
                hits.append((m.start(), "base64", dec or form.decode()))
        b32 = base64.b32encode(pb)[:len(pb) * 8 // 5]
        for m in re.finditer(re.escape(b32), data):
            hits.append((m.start(), "base32", data[m.start():m.start() + 80].decode(errors="replace")))
        for n in range(1, 26):
            needle = caesar(pb, n)
            for m in re.finditer(re.escape(needle), data):
                plain = caesar(data[m.start():m.start() + 120], 26 - n)
                hits.append((m.start(), f"rot{n}" if n != 13 else "rot13", grab(plain, 0)))
        if xor:
            for k in range(1, 256):
                needle = bytes(b ^ k for b in pb)
                for m in re.finditer(re.escape(needle), data):
                    plain = bytes(b ^ k for b in data[m.start():m.start() + 120])
                    hits.append((m.start(), f"xor 0x{k:02x}", grab(plain, 0)))
    return sorted(set(hits))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+", help="files/dirs, or - for stdin")
    ap.add_argument("-p", "--prefix", action="append", help="flag prefix incl. '{' (repeatable)")
    ap.add_argument("-r", "--recursive", action="store_true")
    ap.add_argument("--xor", action="store_true", help="also try all single-byte XOR keys")
    ap.add_argument("--max-size", type=int, default=512, help="skip files larger than N MB")
    a = ap.parse_args(argv)
    prefixes = [p if p.endswith("{") else p + "{" for p in (a.prefix or DEFAULT_PREFIXES)]
    sources = []
    for p in a.paths:
        if p == "-":
            sources.append(("<stdin>", sys.stdin.buffer.read()))
            continue
        path = Path(p)
        files = [f for f in path.rglob("*") if f.is_file()] if path.is_dir() and a.recursive else [path]
        for f in files:
            if not f.is_file():
                print(f"skip {f}", file=sys.stderr)
                continue
            if f.stat().st_size > a.max_size * 1024 * 1024:
                print(f"skip {f} (> {a.max_size} MB)", file=sys.stderr)
                continue
            sources.append((str(f), f.read_bytes()))
    total = 0
    for name, data in sources:
        for off, how, text in search(data, prefixes, a.xor):
            total += 1
            print(f"{name}:{off:#x}  [{how}]  {text}")
    if not total:
        print("no hits (try --xor, another -p prefix, or decompress/extract first)", file=sys.stderr)
    return 0 if total else 1


if __name__ == "__main__":
    sys.exit(main())
