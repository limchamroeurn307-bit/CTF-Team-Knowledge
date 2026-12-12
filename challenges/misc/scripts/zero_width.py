#!/usr/bin/env python3
"""zero_width.py - find and decode invisible Unicode characters and look-alike letters in text.

    python3 zero_width.py note.txt                 # report + decode (2 zero-width chars -> bits)
    python3 zero_width.py note.txt --map 200c=0,200b=1      # force the bit mapping
    python3 zero_width.py - < text.txt

Reports every format/invisible character (U+200B..U+200F, U+2060..U+2064, U+FEFF, tag characters),
non-ASCII look-alikes (Cyrillic/Greek letters that look Latin), then tries the common encodings:
two invisible characters as 0/1 (both mappings), tag characters (U+E0020..E007E) as ASCII.
"""
import argparse
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path


def bits_to_bytes(bits):
    return bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits) - 7, 8))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--map", help="e.g. 200b=0,200c=1")
    a = ap.parse_args()
    text = sys.stdin.read() if a.file == "-" else Path(a.file).read_text(encoding="utf-8")
    inv = [c for c in text if unicodedata.category(c) in ("Cf", "Mn", "Co") or 0xE0000 <= ord(c) <= 0xE007F]
    cnt = Counter(inv)
    print(f"{len(text)} characters, {len(inv)} invisible/format characters")
    for c, n in cnt.most_common():
        print(f"  U+{ord(c):04X} {unicodedata.name(c, '?'):35} x{n}")
    looks = [(c, unicodedata.name(c, "?")) for c in dict.fromkeys(text) if ord(c) > 127 and unicodedata.category(c).startswith("L")]
    for c, name in looks[:20]:
        print(f"  look-alike? {c!r} {name}")
    tags = "".join(chr(ord(c) - 0xE0000) for c in text if 0xE0020 <= ord(c) <= 0xE007E)
    if tags:
        print(f"tag characters -> {tags!r}")
    zw = [c for c in text if c in "​‌‍⁠﻿"]
    kinds = sorted(set(zw))
    if a.map:
        m = {chr(int(k, 16)): v for k, v in (x.split("=") for x in a.map.split(","))}
        print("decoded:", bits_to_bytes("".join(m[c] for c in zw if c in m)))
    elif len(kinds) == 2:
        for zero, one in (kinds, kinds[::-1]):
            data = bits_to_bytes("".join("0" if c == zero else "1" for c in zw))
            ok = sum(32 <= b < 127 for b in data) / max(len(data), 1)
            print(f"U+{ord(zero):04X}=0, U+{ord(one):04X}=1 -> {data[:120]!r}{'   <- looks like text' if ok > 0.9 else ''}")
            for f in re.findall(rb"[A-Za-z0-9_]{2,10}\{[^}]{3,80}\}", data):
                print("FLAG:", f.decode())
    elif len(kinds) > 2:
        print(f"{len(kinds)} different zero-width characters: maybe base-{len(kinds)} or a tool like stegcloak; try --map")


if __name__ == "__main__":
    main()
