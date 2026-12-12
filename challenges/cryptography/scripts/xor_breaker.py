#!/usr/bin/env python3
"""xor_breaker.py - break XOR "encryption": single-byte, repeating-key, or with known plaintext.

Input is a file (raw bytes, or hex / base64 text: detected automatically) or '-' for stdin.

    python3 xor_breaker.py single ct.hex                 # try all 255 keys, show the best 3
    python3 xor_breaker.py repeat ct.b64 [--max 40]      # key size by Hamming distance, then each column
    python3 xor_breaker.py known secret.png.enc --png    # key from a file header (--png/--zip/--pdf/--gif/--jpg)
    python3 xor_breaker.py known ct.bin --plain 'FLAG{' --offset 0
    python3 xor_breaker.py repeat ct.bin -o out.bin      # also write the decrypted bytes

Limitations: English scoring needs ~20+ bytes per key byte; binary plaintexts (files) need the
`known` mode. Prints the key as hex and as text, and FLAG{...} if found.
"""
import argparse
import base64
import binascii
import re
import sys
from pathlib import Path

HEADERS = {"png": bytes.fromhex("89504e470d0a1a0a0000000d49484452"), "zip": b"PK\x03\x04",
           "pdf": b"%PDF-1.", "gif": b"GIF89a", "jpg": bytes.fromhex("ffd8ffe0")}
FREQ = b" etaoinshrdlcumwfgypbvkjxqz"


def load(path):
    raw = sys.stdin.buffer.read() if path == "-" else Path(path).read_bytes()
    txt = raw.strip()
    if re.fullmatch(rb"(0x)?[0-9a-fA-F\s]+", txt) and len(re.sub(rb"\s|0x", b"", txt)) % 2 == 0:
        return binascii.unhexlify(re.sub(rb"\s|0x", b"", txt)), "hex"
    if re.fullmatch(rb"[A-Za-z0-9+/=\s_-]+", txt) and len(txt) >= 8:
        try:
            s = re.sub(rb"\s", b"", txt).replace(b"-", b"+").replace(b"_", b"/")
            return base64.b64decode(s + b"=" * (-len(s) % 4), validate=True), "base64"
        except binascii.Error:
            pass
    return raw, "raw"


def score(b: bytes) -> float:
    s = 0.0
    for c in b.lower():
        if c in FREQ:
            s += 27 - FREQ.index(c) / 2
        elif 32 <= c < 127 or c in (9, 10, 13):
            s += 1
        else:
            s -= 25
    return s / max(len(b), 1)


def xor(data, key):
    return bytes(d ^ key[i % len(key)] for i, d in enumerate(data))


def best_single(col):
    return max(range(256), key=lambda k: score(bytes(c ^ k for c in col)))


def hamming(a, b):
    return sum(bin(x ^ y).count("1") for x, y in zip(a, b))


def keysizes(data, lo=2, hi=40):
    out = []
    for ks in range(lo, min(hi, len(data) // 4) + 1):
        blocks = [data[i:i + ks] for i in range(0, len(data) - ks + 1, ks)][:30]
        pairs = [(blocks[i], blocks[i + 1]) for i in range(len(blocks) - 1)]
        if pairs:
            out.append((sum(hamming(a, b) for a, b in pairs) / len(pairs) / ks, ks))
    return sorted(out)


def report(data, key, args):
    pt = xor(data, key)
    print(f"key (hex):  {key.hex()}")
    print(f"key (text): {key.decode('latin-1')!r}")
    print(f"plaintext:  {pt[:200]!r}{' ...' if len(pt) > 200 else ''}")
    m = re.search(rb"FLAG\{[^}]{1,100}\}|flag\{[^}]{1,100}\}", pt)
    if m:
        print(f"FLAG: {m.group(0).decode(errors='replace')}")
    if args.output:
        Path(args.output).write_bytes(pt)
        print(f"wrote {args.output}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["single", "repeat", "known"])
    ap.add_argument("file")
    ap.add_argument("--max", type=int, default=40, help="largest key size to test (repeat)")
    ap.add_argument("--plain", help="known plaintext (known mode)")
    ap.add_argument("--offset", type=int, default=0, help="offset of the known plaintext")
    for h in HEADERS:
        ap.add_argument(f"--{h}", action="store_true", help=f"known plaintext = {h.upper()} header")
    ap.add_argument("-o", "--output")
    args = ap.parse_args()
    data, kind = load(args.file)
    print(f"input: {len(data)} bytes ({kind})")
    if not data:
        sys.exit("empty input")
    if args.mode == "single":
        ranked = sorted(((score(bytes(c ^ k for c in data)), k) for k in range(256)), reverse=True)
        for s, k in ranked[:3]:
            print(f"  key 0x{k:02x} score {s:5.1f}  {bytes(c ^ k for c in data)[:60]!r}")
        report(data, bytes([ranked[0][1]]), args)
    elif args.mode == "repeat":
        cands = keysizes(data, 1, args.max)[:6]
        print("best key sizes (normalised Hamming):", ", ".join(f"{ks} ({d:.2f})" for d, ks in cands))
        results = []
        for _, ks in cands:
            key = bytes(best_single(data[i::ks]) for i in range(ks))
            results.append((score(xor(data, key)), ks, key))
        best = max(r[0] for r in results)
        s, ks, key = min((r for r in results if r[0] >= best * 0.97), key=lambda r: r[1])
        print(f"chosen key size {ks} (shortest within 3% of the best score)")
        report(data, key, args)
    else:
        known = next((HEADERS[h] for h in HEADERS if getattr(args, h)), None) or (args.plain or "").encode()
        if not known:
            sys.exit("known mode needs --plain TEXT or a header flag such as --png")
        stream = bytes(d ^ k for d, k in zip(data[args.offset:], known))
        print(f"key stream from known bytes: {stream.hex()}")
        period = next((p for p in range(1, len(stream)) if all(stream[i] == stream[i % p] for i in range(len(stream)))), len(stream))
        if period == len(stream):
            print("no repetition inside the known bytes: key may be longer than the known plaintext")
        key = stream[:period]
        shift = args.offset % len(key)
        key = key[-shift:] + key[:-shift] if shift else key
        report(data, key, args)


if __name__ == "__main__":
    main()
