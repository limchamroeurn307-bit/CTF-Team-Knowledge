# RSA: small e without padding (cube root)

> **Category:** Cryptography · RSA attacks · **Difficulty:** Beginner · **Owner:** P2 · **Lab demo:** `solves/s30_small_e.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [RSA: Håstad broadcast attack](../rsa-hastad-broadcast/README.md) · [RSA basics and small moduli](../rsa-small-modulus/README.md)
> **Practice first:** exercise C30 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** With e = 3 and no padding, a short message satisfies m³ < n, so the modular reduction never happens and c is just m³ over the integers.
- **Objective:** Take the integer e-th root of c.
- **Concepts:** Integer roots, why padding matters.
- **Typical difficulty:** Beginner.

## Recognition

- e = 3 (or 5, 17) and c much shorter (in bits) than n.
- No OAEP/PKCS#1 padding in the code.

## Prerequisites

- If m^e < n then c = m^e exactly.
- Floating-point roots are wrong for big numbers: use integer roots.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| gmpy2 | Fast `isqrt`, `iroot`, `is_square` on huge integers | `gmpy2.iroot(c, 3)` |
| Python | Integer root by binary search if gmpy2 is missing | Newton/binary search |
| RsaCtfTool | Tries many RSA attacks automatically (not run in this lab) | `RsaCtfTool --publickey key.pub --decryptfile c.bin` |

### Scripts and automation

- `gmpy2.iroot(c, e)` returns `(root, exact)`; exact must be True

## Solving workflow

1. Compare c.bit_length() with n.bit_length().
2. Take iroot(c, e).
3. If not exact: m^e wrapped a few times; try iroot(c + k·n, e) for small k.

**If that fails:**
- Same m sent to several recipients → [Håstad](../rsa-hastad-broadcast/README.md).
- Known prefix + small unknown part → Coppersmith in Sage.

## Worked example (verified in the local lab)

`pub.json`: 2048-bit n, e = 3, textbook encryption of a short flag.

Challenge files (`public/30/`): `README.txt`, `pub.json`

<!-- BEGIN demo-code s30 -->
_File: `challenges/cryptography/scripts/lab/solves/s30_small_e.py`_

```python
"""30 Small public exponent without padding: m^3 < n, so c = m^3 exactly and m = cube root of c."""
import json
from gmpy2 import iroot
from Crypto.Util.number import long_to_bytes
from common import pub, show, done, find_flag

k = json.loads(pub("30", "pub.json"))
show("sizes", f"n {k['n'].bit_length()} bits, c {k['c'].bit_length()} bits (c << n: no modular reduction happened)")
m, exact = iroot(k["c"], k["e"])
show("exact cube root", exact)
done(find_flag(long_to_bytes(int(m))))
```
<!-- END demo-code s30 -->

Output of the verified run:

<!-- BEGIN demo-output s30 -->
```text
$ python3 solves/s30_small_e.py
sizes: n 2048 bits, c 787 bits (c << n: no modular reduction happened)
    exact cube root: True
[+] FLAG: FLAG{cube_root_no_modulus_needed}
```
<!-- END demo-output s30 -->

**Why it works:** the flag is ~200 bits, so m³ is ~600 bits, well below the 2048-bit n: the ciphertext is simply m³.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s30 -->
_File: `challenges/cryptography/scripts/lab/solves/s30_small_e.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 30 e = 3, no padding, short message: m^3 < n, so c is just m^3 and an integer cube root gives m.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
J=../public/30/pub.json
python3 - "$(jq -r .c $J)" "$(jq -r .n $J)" <<'PY' | tee /tmp/pt.txt
import sys
from gmpy2 import iroot
c, n = map(int, sys.argv[1:])
print(f"    c: {c.bit_length()} bits, n: {n.bit_length()} bits", file=sys.stderr)
m, exact = iroot(c, 3)
print(f"    exact cube root: {exact}", file=sys.stderr)
print(int(m).to_bytes((int(m).bit_length() + 7) // 8, "big").decode())
PY
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
```
<!-- END demo-kali s30 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s30 -->
```text
$ bash solves/s30_small_e.sh
c: 787 bits, n: 2048 bits
    exact cube root: True
FLAG{cube_root_no_modulus_needed}
[+] FLAG: FLAG{cube_root_no_modulus_needed}
```
<!-- END demo-kali-output s30 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Using `c ** (1/3)` (float).
- Giving up when the root is not exact instead of adding multiples of n.

### Advanced techniques and variations

- Coppersmith's stereotyped-message attack when only part of m is unknown.

## Quick reference

| Clue / situation | First action |
|---|---|
| e = 3, short c | `gmpy2.iroot(c, 3)` |
