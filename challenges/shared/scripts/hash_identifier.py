#!/usr/bin/env python3
"""hash_identifier.py - guess what a hash/digest is, and print the matching hashcat mode
and john format, plus a quick wordlist check.

Usage
    python3 hash_identifier.py 5f4dcc3b5aa765d61d8327deb882cf99
    python3 hash_identifier.py '$2b$12$abc...'
    python3 hash_identifier.py -f hashes.txt
    python3 hash_identifier.py 5f4dcc3b5aa765d61d8327deb882cf99 -w words.txt   # try to crack (fast types only)

Identification is by format, so several candidates are normal (MD5 and NTLM look identical).
Ordering puts the most common CTF answer first.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys

# (regex, name, hashcat mode, john format)
RULES = [
    (r"^\$2[abxy]?\$\d{2}\$[./A-Za-z0-9]{53}$", "bcrypt", "3200", "bcrypt"),
    (r"^\$argon2(id|i|d)\$", "Argon2", "34000", "argon2"),
    (r"^\$6\$", "sha512crypt (Linux /etc/shadow)", "1800", "sha512crypt"),
    (r"^\$5\$", "sha256crypt", "7400", "sha256crypt"),
    (r"^\$1\$", "md5crypt", "500", "md5crypt"),
    (r"^\$apr1\$", "Apache apr1 md5", "1600", "md5crypt"),
    (r"^\$y\$", "yescrypt (modern Linux shadow)", "-", "crypt"),
    (r"^\$P\$|^\$H\$", "phpass (WordPress/phpBB)", "400", "phpass"),
    (r"^pbkdf2_sha256\$", "Django PBKDF2-SHA256", "10000", "django"),
    (r"^sha1\$\w+\$[a-f0-9]{40}$", "Django SHA1 (legacy)", "124", "-"),
    (r"^\$krb5tgs\$", "Kerberos TGS (kerberoast)", "13100", "krb5tgs"),
    (r"^\$krb5asrep\$", "Kerberos AS-REP", "18200", "krb5asrep"),
    (r"^[a-zA-Z0-9+/]{27}=$", "base64 SHA1 (LDAP {SHA})?", "101", "-"),
    (r"^\{SSHA\}", "LDAP salted SHA1", "111", "-"),
    (r"^[a-f0-9]{32}:[a-f0-9]+$", "md5($pass.$salt) or similar salted MD5", "10/20", "-"),
    (r"^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$", "JWT (crack HMAC secret)", "16500", "HMAC-SHA256"),
    (r"^[a-fA-F0-9]{8}$", "CRC32 / Adler32", "11500", "crc32"),
    (r"^[a-fA-F0-9]{16}$", "MySQL323 / half-MD5 / DES-based", "200", "mysql"),
    (r"^\*[A-F0-9]{40}$", "MySQL 4.1+ (SHA1(SHA1))", "300", "mysql-sha1"),
    (r"^[a-fA-F0-9]{32}$", "MD5  (also: NTLM, MD4, LM)", "0 (NTLM: 1000)", "raw-md5 / nt"),
    (r"^[a-fA-F0-9]{40}$", "SHA1  (also: RIPEMD-160)", "100", "raw-sha1"),
    (r"^[a-fA-F0-9]{56}$", "SHA224 / SHA3-224", "1300", "raw-sha224"),
    (r"^[a-fA-F0-9]{64}$", "SHA256  (also: SHA3-256, BLAKE2s, Keccak-256)", "1400", "raw-sha256"),
    (r"^[a-fA-F0-9]{96}$", "SHA384 / SHA3-384", "10800", "raw-sha384"),
    (r"^[a-fA-F0-9]{128}$", "SHA512  (also: SHA3-512, BLAKE2b, Whirlpool)", "1700", "raw-sha512"),
]

FAST = {32: [("md5", lambda b: hashlib.md5(b).hexdigest()),
             ("ntlm", lambda b: hashlib.new("md4", b.decode(errors="ignore").encode("utf-16-le")).hexdigest()
              if "md4" in hashlib.algorithms_available else None)],
        40: [("sha1", lambda b: hashlib.sha1(b).hexdigest())],
        56: [("sha224", lambda b: hashlib.sha224(b).hexdigest()),
             ("sha3_224", lambda b: hashlib.sha3_224(b).hexdigest())],
        64: [("sha256", lambda b: hashlib.sha256(b).hexdigest()),
             ("sha3_256", lambda b: hashlib.sha3_256(b).hexdigest())],
        96: [("sha384", lambda b: hashlib.sha384(b).hexdigest())],
        128: [("sha512", lambda b: hashlib.sha512(b).hexdigest()),
              ("sha3_512", lambda b: hashlib.sha3_512(b).hexdigest())]}


def identify(h: str):
    h = h.strip()
    return [(name, mode, john) for rx, name, mode, john in RULES if re.match(rx, h)]


def crack(h: str, wordlist: str):
    h = h.strip().lower()
    algos = FAST.get(len(h))
    if not algos or not re.fullmatch(r"[a-f0-9]+", h):
        return None
    with open(wordlist, "rb") as fh:
        for line in fh:
            w = line.rstrip(b"\r\n")
            for name, fn in algos:
                v = fn(w)
                if v and v == h:
                    return name, w.decode(errors="replace")
    return None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("hash", nargs="?")
    ap.add_argument("-f", "--file", help="one hash per line")
    ap.add_argument("-w", "--wordlist", help="try to crack fast unsalted hashes")
    a = ap.parse_args(argv)
    items = []
    if a.hash:
        items.append(a.hash)
    if a.file:
        try:
            items += [l.strip() for l in open(a.file, encoding="utf-8", errors="ignore") if l.strip()]
        except OSError as e:
            ap.error(str(e))
    if not items:
        ap.error("give a hash or -f FILE")
    rc = 1
    for h in items:
        cands = identify(h)
        print(f"{h[:70]}{'...' if len(h) > 70 else ''}  (length {len(h)})")
        if not cands:
            print("   unknown format: maybe encoded (try encoding_detector.py) or truncated")
        for name, mode, john in cands:
            rc = 0
            print(f"   - {name:45} hashcat -m {mode:<14} john --format={john}")
        if a.wordlist and cands:
            try:
                res = crack(h, a.wordlist)
            except OSError as e:
                print(f"   wordlist error: {e}")
                res = None
            print(f"   CRACKED [{res[0]}]: {res[1]}" if res else "   not in wordlist (or slow/salted type: use hashcat)")
    return rc


if __name__ == "__main__":
    sys.exit(main())
