# LFSR keystreams (Berlekamp-Massey)

> **Category:** Cryptography · Randomness · **Difficulty:** Intermediate · **Owner:** P2 · **Lab demo:** `solves/s38_lfsr.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Mersenne Twister (MT19937) state recovery](../mersenne-twister-prediction/README.md) · [Known-plaintext attack (XOR with file headers)](../known-plaintext-attack/README.md)
> **Practice first:** exercise C38 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** A linear-feedback shift register is fully determined by 2L output bits. Known plaintext gives keystream bits; Berlekamp-Massey finds the shortest LFSR that produces them.
- **Objective:** Recover the LFSR from known plaintext and regenerate the whole keystream.
- **Concepts:** Linear recurrences over GF(2), linear complexity, bit ordering.
- **Typical difficulty:** Intermediate.

## Recognition

- Code with a state, taps and `state >> 1 | bit << (L-1)` updates.
- Encrypted file with a predictable header (PEM, PNG, ZIP).
- Words: LFSR, shift register, taps, polynomial.

## Prerequisites

- Keystream = known plaintext ⊕ ciphertext.
- Bit order inside each byte (LSB-first vs. MSB-first) must match the cipher.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Python | Berlekamp-Massey in ~15 lines | see the worked example |
| SageMath | Number theory, curves, discrete logs, lattices | `discrete_log(Mod(h, p), Mod(g, p))` |
| xortool-xor | Apply the regenerated keystream | `xortool-xor -f ct -f ks.bin -n` |

### Scripts and automation

- Sage: `berlekamp_massey([GF(2)(b) for b in bits])` returns the connection polynomial

## Solving workflow

1. XOR the known header to get keystream bytes; expand to bits in the cipher's order.
2. Need ≥ 2L bits (L = register length).
3. Run Berlekamp-Massey → connection polynomial and L.
4. Extend the recurrence for the full length; XOR with the ciphertext.

**If that fails:**
- Taps known: the first L output bits are often the state itself, so just run the register.
- Non-linear combiner (Geffe) → correlation attack per register.

## Worked example (verified in the local lab)

`flag.pem.enc`: a PEM-style file XORed with a 32-bit LFSR keystream, bits emitted LSB-first.

Challenge files (`public/38/`): `README.txt`, `flag.pem.enc`

<!-- BEGIN demo-code s38 -->
_File: `challenges/cryptography/scripts/lab/solves/s38_lfsr.py`_

```python
"""38 LFSR keystream: the known PEM header gives 168 keystream bits; Berlekamp-Massey finds the
shortest LFSR producing them (length 32), which then generates the rest of the keystream."""
from common import pub, step, show, done, find_flag

ct = pub("38", "flag.pem.enc", "rb")
known = b"-----BEGIN FLAG-----\n"
ks = bytes(a ^ b for a, b in zip(ct, known))
bits = [(byte >> j) & 1 for byte in ks for j in range(8)]          # LSB-first, as the README says
show("known keystream bits", len(bits))


def berlekamp_massey(s):
    c, b, L, m = [1] + [0] * len(s), [1] + [0] * len(s), 0, -1
    for n in range(len(s)):
        d = s[n]
        for i in range(1, L + 1):
            d ^= c[i] & s[n - i]
        if d:
            t = c[:]
            for i in range(n - m, len(s) + 1):
                c[i] ^= b[i - n + m]
            if 2 * L <= n:
                L, m, b = n + 1 - L, n, t
    return L, c[:L + 1]


L, c = berlekamp_massey(bits)
show("linear complexity", L)
step("Extend: s[n] = XOR of c[i] * s[n-i]")
out = bits[:]
while len(out) < len(ct) * 8:
    n = len(out)
    out.append(sum(c[i] & out[n - i] for i in range(1, L + 1)) & 1)
stream = bytes(sum(out[i * 8 + j] << j for j in range(8)) for i in range(len(ct)))
pt = bytes(a ^ b for a, b in zip(ct, stream))
show("plaintext", pt)
done(find_flag(pt))
```
<!-- END demo-code s38 -->

Output of the verified run:

<!-- BEGIN demo-output s38 -->
```text
$ python3 solves/s38_lfsr.py
known keystream bits: 168
    linear complexity: 31
[*] Extend: s[n] = XOR of c[i] * s[n-i]
    plaintext: b'-----BEGIN FLAG-----\nFLAG{berlekamp_massey_rebuilds_lfsr}\n-----END FLAG-----\n'
[+] FLAG: FLAG{berlekamp_massey_rebuilds_lfsr}
```
<!-- END demo-output s38 -->

**Why it works:** the 21-byte PEM header gives 168 keystream bits, more than the 64 needed for a 32-bit register.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s38 -->
_File: `challenges/cryptography/scripts/lab/solves/s38_lfsr.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 38 LFSR keystream: XOR the known PEM header to get 168 keystream bits, Berlekamp-Massey (python3) finds
# the 32-bit LFSR and writes the full keystream, xortool-xor applies it.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
P=../public/38
python3 - $P/flag.pem.enc <<'PY'
import sys
ct = open(sys.argv[1], "rb").read()
ks = bytes(a ^ b for a, b in zip(ct, b"-----BEGIN FLAG-----\n"))
s = [(x >> j) & 1 for x in ks for j in range(8)]                  # LSB-first
c, b, L, m = [1] + [0] * len(s), [1] + [0] * len(s), 0, -1       # Berlekamp-Massey
for n in range(len(s)):
    d = s[n]
    for i in range(1, L + 1): d ^= c[i] & s[n - i]
    if d:
        t = c[:]
        for i in range(n - m, len(s) + 1): c[i] ^= b[i - n + m]
        if 2 * L <= n: L, m, b = n + 1 - L, n, t
print(f"    {len(s)} known bits, linear complexity {L}", file=sys.stderr)
while len(s) < 8 * len(ct):
    s.append(sum(c[i] & s[-i] for i in range(1, L + 1)) & 1)
open("/tmp/ks38.bin", "wb").write(bytes(sum(s[8 * i + j] << j for j in range(8)) for i in range(len(ct))))
PY
xortool-xor -f $P/flag.pem.enc -f /tmp/ks38.bin -n | tee /tmp/pt.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
```
<!-- END demo-kali s38 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s38 -->
```text
$ bash solves/s38_lfsr.sh
168 known bits, linear complexity 31
-----BEGIN FLAG-----
FLAG{berlekamp_massey_rebuilds_lfsr}
-----END FLAG-----

[+] FLAG: FLAG{berlekamp_massey_rebuilds_lfsr}
```
<!-- END demo-kali-output s38 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Wrong bit order (MSB-first) gives a long, wrong recurrence (complexity near n/2).
- Too few known bits.

### Advanced techniques and variations

- Linear complexity ≈ n/2 means the stream is not a short LFSR.
- Galois vs. Fibonacci configurations produce the same sequences with different tap notation.

## Quick reference

| Clue / situation | First action |
|---|---|
| Known header + LFSR | Berlekamp-Massey |
| Complexity ≈ n/2 | Wrong bit order or non-linear |
