#!/usr/bin/env python3
"""classic_solver.py - identify and break simple classical ciphers (English plaintext).

    python3 classic_solver.py analyze ct.txt        # IC, top letters, best guess of the cipher family
    python3 classic_solver.py caesar ct.txt         # rank all 25 shifts (chi-squared)
    python3 classic_solver.py vigenere ct.txt       # key length by IC, key by chi-squared per column
    python3 classic_solver.py affine ct.txt         # all 312 keys, ranked

Non-letters are kept in place and don't consume key letters. Limitations: needs roughly
100+ letters for reliable statistics; for substitution use quipqiup or the crypto lab's
hill-climbing solve (solves/s04_substitution.py).
"""
import argparse
import sys
from math import gcd
from pathlib import Path

EN = [8.2, 1.5, 2.8, 4.3, 12.7, 2.2, 2.0, 6.1, 7.0, 0.15, 0.77, 4.0, 2.4, 6.7, 7.5, 1.9, 0.095, 6.0, 6.3, 9.1,
      2.8, 0.98, 2.4, 0.15, 2.0, 0.074]


def letters(t):
    return [ord(c) - 65 for c in t.upper() if "A" <= c <= "Z"]


def chi2(nums):
    n = len(nums) or 1
    counts = [0] * 26
    for x in nums:
        counts[x] += 1
    return sum((counts[i] - n * EN[i] / 100) ** 2 / (n * EN[i] / 100) for i in range(26))


def ic(nums):
    n = len(nums)
    if n < 2:
        return 0.0
    counts = [nums.count(i) for i in range(26)]
    return sum(c * (c - 1) for c in counts) / (n * (n - 1))


def apply(text, fn):
    """fn(letter_index, position_among_letters) -> new letter index; keeps case and non-letters."""
    out, j = [], 0
    for c in text:
        if c.isalpha() and c.isascii():
            base = 65 if c.isupper() else 97
            out.append(chr(fn(ord(c.upper()) - 65, j) % 26 + base))
            j += 1
        else:
            out.append(c)
    return "".join(out)


def caesar(text, top=5):
    nums = letters(text)
    ranked = sorted((chi2([(x - k) % 26 for x in nums]), k) for k in range(26))
    for s, k in ranked[:top]:
        print(f"  shift {k:2d}  chi2 {s:8.1f}  {apply(text, lambda x, j: x - k)[:70]!r}")
    return apply(text, lambda x, j: x - ranked[0][1])


def vigenere(text, maxlen=20):
    nums = letters(text)
    scores = [(sum(ic(nums[i::L]) for i in range(L)) / L, L) for L in range(1, maxlen + 1)]
    for v, L in scores:
        print(f"  key length {L:2d}: avg IC {v:.4f}{'  <-' if v > 0.058 else ''}")
    good = [L for v, L in scores if v > 0.058]
    L = good[0] if good else max(scores)[1]
    key = [min(range(26), key=lambda k: chi2([(x - k) % 26 for x in nums[i::L]])) for i in range(L)]
    print(f"key length {L}, key: {''.join(chr(k + 65) for k in key)}")
    return apply(text, lambda x, j: x - key[j % L])


def affine(text, top=5):
    nums = letters(text)
    res = []
    for a in (a for a in range(1, 26) if gcd(a, 26) == 1):
        ai = pow(a, -1, 26)
        for b in range(26):
            res.append((chi2([ai * (x - b) % 26 for x in nums]), a, b))
    res.sort()
    for s, a, b in res[:top]:
        ai = pow(a, -1, 26)
        print(f"  a={a:2d} b={b:2d} chi2 {s:8.1f}  {apply(text, lambda x, j: ai * (x - b))[:60]!r}")
    _, a, b = res[0]
    ai = pow(a, -1, 26)
    return apply(text, lambda x, j: ai * (x - b))


def analyze(text):
    nums = letters(text)
    v = ic(nums)
    order = "".join(chr(i + 65) for i in sorted(range(26), key=lambda i: -nums.count(i)))[:8]
    print(f"letters: {len(nums)}   IC: {v:.4f} (English 0.066, random 0.038)   top letters: {order}")
    if len(nums) < 60:
        print("guess: too short for reliable statistics; try known plaintext / all keys")
    elif v > 0.058:
        if set(order[:4]) & set("ETAO") and chi2(nums) < 150:
            print("guess: English letter counts unchanged -> TRANSPOSITION (or plaintext)")
        else:
            print("guess: monoalphabetic -> try `caesar`, then `affine`, then a substitution solver")
    else:
        print("guess: flat frequencies -> polyalphabetic: try `vigenere` (or not a classical cipher)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["analyze", "caesar", "vigenere", "affine"])
    ap.add_argument("file", help="ciphertext file or - for stdin")
    args = ap.parse_args()
    text = sys.stdin.read() if args.file == "-" else Path(args.file).read_text()
    if args.mode == "analyze":
        analyze(text)
        return
    pt = {"caesar": caesar, "vigenere": vigenere, "affine": affine}[args.mode](text)
    print("best plaintext:")
    print(pt[:1000])


if __name__ == "__main__":
    main()
