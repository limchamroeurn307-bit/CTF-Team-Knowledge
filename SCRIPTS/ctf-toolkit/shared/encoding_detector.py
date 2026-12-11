#!/usr/bin/env python3
"""encoding_detector.py - recursively peel encodings off a string until it stops changing,
printing every layer. A pure-Python, offline "CyberChef Magic".

Tries, in order of how distinctive the alphabet is: hex, binary (01 groups), decimal
bytes, octal, base32, base58, base85/ascii85, base64/base64url, URL-encoding, HTML
entities, unicode escapes, gzip/zlib, ROT13, reversed text, Morse.
A layer is accepted only if the result scores as "more readable" (or is a known
container like gzip), which stops false positives such as decoding plain words as base64.

Usage
    python3 encoding_detector.py "NjY2YzYxNjc3YjY4NjU3ODVmNjk2ZTVmNjI2MTczNjUzNjM0N2Q="
    echo "..." | python3 encoding_detector.py -
    python3 encoding_detector.py -f blob.txt --max-depth 20
"""
from __future__ import annotations

import argparse
import base64
import binascii
import codecs
import gzip
import html
import re
import string
import sys
import urllib.parse
import zlib

B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
MORSE = {".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E", "..-.": "F", "--.": "G",
         "....": "H", "..": "I", ".---": "J", "-.-": "K", ".-..": "L", "--": "M", "-.": "N",
         "---": "O", ".--.": "P", "--.-": "Q", ".-.": "R", "...": "S", "-": "T", "..-": "U",
         "...-": "V", ".--": "W", "-..-": "X", "-.--": "Y", "--..": "Z", "-----": "0",
         ".----": "1", "..---": "2", "...--": "3", "....-": "4", ".....": "5", "-....": "6",
         "--...": "7", "---..": "8", "----.": "9", "..--.-": "_", "-.--.": "{", "-.--.-": "}"}
FLAG_RE = re.compile(rb"[A-Za-z0-9_]{2,12}\{[^{}]{2,120}\}")


def score(b: bytes) -> float:
    """Fraction of bytes that look like normal text (letters, digits, punctuation, space)."""
    if not b:
        return 0.0
    good = sum(chr(c) in string.printable for c in b)
    return good / len(b)


def d_hex(s: bytes):
    t = re.sub(rb"[\s:]|0x|\\x", b"", s)
    if len(t) >= 4 and len(t) % 2 == 0 and re.fullmatch(rb"[0-9a-fA-F]+", t):
        return bytes.fromhex(t.decode())


def d_bin(s: bytes):
    t = re.sub(rb"\s", b"", s)
    if len(t) >= 8 and len(t) % 8 == 0 and re.fullmatch(rb"[01]+", t):
        return int(t, 2).to_bytes(len(t) // 8, "big")


def d_dec(s: bytes):
    parts = re.split(rb"[\s,]+", s.strip())
    if len(parts) >= 3 and all(re.fullmatch(rb"\d{1,3}", p) and int(p) < 256 for p in parts):
        return bytes(int(p) for p in parts)


def d_oct(s: bytes):
    parts = re.split(rb"[\s,\\]+", s.strip())
    parts = [p for p in parts if p]
    if len(parts) >= 3 and all(re.fullmatch(rb"[0-7]{3}", p) for p in parts):
        return bytes(int(p, 8) for p in parts)


def d_b32(s: bytes):
    t = s.strip()
    if len(t) >= 8 and re.fullmatch(rb"[A-Z2-7]+=*", t):
        try:
            return base64.b32decode(t + b"=" * (-len(t) % 8))
        except binascii.Error:
            return None


def d_b58(s: bytes):
    t = s.strip().decode(errors="ignore")
    if len(t) >= 6 and all(c in B58 for c in t):
        n = 0
        for c in t:
            n = n * 58 + B58.index(c)
        raw = n.to_bytes((n.bit_length() + 7) // 8, "big")
        return b"\x00" * (len(t) - len(t.lstrip("1"))) + raw


def d_b85(s: bytes):
    t = s.strip()
    if t.startswith(b"<~") and t.endswith(b"~>"):
        try:
            return base64.a85decode(t, adobe=True)
        except ValueError:
            return None
    if len(t) >= 10 and re.fullmatch(rb"[!-u]+", t):
        try:
            return base64.a85decode(t)
        except ValueError:
            return None


def d_b64(s: bytes):
    t = re.sub(rb"\s", b"", s)
    if len(t) >= 8 and re.fullmatch(rb"[A-Za-z0-9+/\-_]+={0,2}", t):
        try:
            if b"-" in t or b"_" in t:
                return base64.urlsafe_b64decode(t + b"=" * (-len(t) % 4))
            return base64.b64decode(t + b"=" * (-len(t) % 4), validate=True)
        except (binascii.Error, ValueError):
            return None


def d_url(s: bytes):
    if re.search(rb"%[0-9a-fA-F]{2}", s):
        return urllib.parse.unquote_to_bytes(s)


def d_html(s: bytes):
    if re.search(rb"&(#\d+|#x[0-9a-fA-F]+|[a-z]+);", s):
        return html.unescape(s.decode(errors="ignore")).encode()


def d_uni(s: bytes):
    if re.search(rb"\\u[0-9a-fA-F]{4}|\\x[0-9a-fA-F]{2}", s):
        try:
            return codecs.decode(s.decode(), "unicode_escape").encode("latin-1", errors="ignore")
        except (UnicodeDecodeError, UnicodeEncodeError):
            return None


def d_gzip(s: bytes):
    if s[:2] == b"\x1f\x8b":
        return gzip.decompress(s)
    if s[:1] == b"\x78" and len(s) > 2:
        try:
            return zlib.decompress(s)
        except zlib.error:
            return None


def d_morse(s: bytes):
    t = s.strip().decode(errors="ignore")
    if len(t) >= 5 and re.fullmatch(r"[.\-/ |]+", t):
        words = re.split(r"\s*[/|]\s*", t)
        return " ".join("".join(MORSE.get(c, "?") for c in w.split()) for w in words).encode()


def d_rot13(s: bytes):
    t = s.decode(errors="ignore")
    if re.search(r"[A-Za-z]{2,12}\{", codecs.encode(t, "rot13")) and not re.search(r"[A-Za-z]{2,12}\{.*\}", t):
        return codecs.encode(t, "rot13").encode()


def d_rev(s: bytes):
    if re.search(rb"\}.*\{[A-Za-z0-9_]{2,12}$", s.strip()):
        return s.strip()[::-1]


DECODERS = [("hex", d_hex), ("binary", d_bin), ("decimal", d_dec), ("octal", d_oct),
            ("gzip/zlib", d_gzip), ("base32", d_b32), ("base64", d_b64), ("base85", d_b85),
            ("base58", d_b58), ("url", d_url), ("html", d_html), ("unicode-escape", d_uni),
            ("morse", d_morse), ("rot13", d_rot13), ("reverse", d_rev)]


def peel(data: bytes, max_depth: int):
    chain = []
    for _ in range(max_depth):
        if FLAG_RE.search(data) and data.strip() == FLAG_RE.search(data).group(0):
            break
        for name, fn in DECODERS:
            try:
                out = fn(data)
            except Exception:
                out = None
            if not out or out == data:
                continue
            container = name == "gzip/zlib" or out[:2] == b"\x1f\x8b" or (
                out[:1] == b"\x78" and out[1:2] in (b"\x01", b"\x5e", b"\x9c", b"\xda"))
            if container or score(out) >= max(0.85, score(data) - 0.05) or FLAG_RE.search(out):
                chain.append((name, out))
                data = out
                break
        else:
            break
    return chain


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("text", nargs="?", help="input string, or - for stdin")
    ap.add_argument("-f", "--file")
    ap.add_argument("--max-depth", type=int, default=15)
    a = ap.parse_args(argv)
    if a.file:
        data = open(a.file, "rb").read().strip()
    elif a.text == "-" or a.text is None:
        data = sys.stdin.buffer.read().strip()
    else:
        data = a.text.encode()
    if not data:
        ap.error("empty input")
    chain = peel(data, a.max_depth)
    if not chain:
        print("no known encoding recognised (could be encryption, a custom alphabet, or XOR:"
              " try crypto/xor_solver or CyberChef)")
        return 1
    for i, (name, out) in enumerate(chain, 1):
        shown = out.decode(errors="replace")
        print(f"layer {i:2d} [{name:14}] {shown[:200]}{'...' if len(shown) > 200 else ''}")
    m = FLAG_RE.search(chain[-1][1])
    if m:
        print(f"[+] flag-like: {m.group(0).decode(errors='replace')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
