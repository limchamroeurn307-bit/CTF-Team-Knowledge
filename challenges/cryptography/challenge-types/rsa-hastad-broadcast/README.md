# RSA: Håstad broadcast attack

> **Category:** Cryptography · RSA attacks · **Difficulty:** Intermediate · **Owner:** P2 · **Lab demo:** `solves/s33_hastad.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [RSA: small e without padding (cube root)](../rsa-small-exponent/README.md) · [RSA: common modulus attack](../rsa-common-modulus/README.md)
> **Practice first:** exercise C33 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** The same message sent with e = 3 to three recipients (three different n) can be recovered: CRT combines the ciphertexts into m³ mod n1·n2·n3, which equals m³.
- **Objective:** CRT, then an integer cube root.
- **Concepts:** Chinese Remainder Theorem, small e.
- **Typical difficulty:** Intermediate.

## Recognition

- e (≥) ciphertexts of the same message under different moduli with the same small e.
- Story: broadcast, announcement, group message.

## Prerequisites

- CRT: x ≡ cᵢ (mod nᵢ) has one solution mod N = Πnᵢ when the nᵢ are coprime.
- m < every nᵢ, so m³ < N.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| sympy `crt` | CRT for lists | `crt(ns, cs)` |
| gmpy2 | Fast `isqrt`, `iroot`, `is_square` on huge integers | `gmpy2.iroot(c, 3)` |
| RsaCtfTool | Tries many RSA attacks automatically (not run in this lab) | `RsaCtfTool --publickey key.pub --decryptfile c.bin` |

### Scripts and automation

- CRT by hand in one line: `sum(c*(N//n)*pow(N//n,-1,n) for n,c in zip(ns,cs)) % N`

## Solving workflow

1. Collect e pairs (n, c).
2. Check the moduli are pairwise coprime (if not: gcd factors them, see shared primes).
3. x = CRT(c, n); m = iroot(x, e) must be exact.
4. Convert to bytes.

**If that fails:**
- Messages differ by a known linear padding (aᵢ·m + bᵢ) → generalised Håstad with Coppersmith (Sage).

## Worked example (verified in the local lab)

`broadcast.json`: three 512-bit moduli, e = 3, the same flag encrypted for each.

Challenge files (`public/33/`): `README.txt`, `broadcast.json`

<!-- BEGIN demo-code s33 -->
_File: `challenges/cryptography/scripts/lab/solves/s33_hastad.py`_

```python
"""33 Hastad broadcast: the same m sent with e = 3 to three moduli. CRT combines the three
ciphertexts into m^3 mod (n1 n2 n3); since m^3 < n1 n2 n3, an integer cube root gives m."""
import json
from gmpy2 import iroot
from sympy.ntheory.modular import crt
from Crypto.Util.number import long_to_bytes
from common import pub, step, show, done, find_flag

keys = json.loads(pub("33", "broadcast.json"))
ns, cs = [k["n"] for k in keys], [k["c"] for k in keys]
x, N = crt(ns, cs)
show("combined modulus", f"{int(N).bit_length()} bits")
m, exact = iroot(int(x), 3)
show("exact cube root", exact)
done(find_flag(long_to_bytes(int(m))))
```
<!-- END demo-code s33 -->

Output of the verified run:

<!-- BEGIN demo-output s33 -->
```text
$ python3 solves/s33_hastad.py
combined modulus: 1534 bits
    exact cube root: True
[+] FLAG: FLAG{crt_then_cube_root}
```
<!-- END demo-output s33 -->

**Why it works:** the combined modulus is ~1536 bits and m³ is ~700 bits, so the CRT result is exactly m³.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s33 -->
_File: `challenges/cryptography/scripts/lab/solves/s33_hastad.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 33 Hastad broadcast: three (n, c) pairs with e = 3. CRT gives m^3 mod n1*n2*n3, which is m^3 itself.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
J=../public/33/broadcast.json
python3 - $(jq -r '.[] | .n, .c' $J) <<'PY' | tee /tmp/pt.txt
import sys
from gmpy2 import iroot
v = list(map(int, sys.argv[1:])); ns, cs = v[0::2], v[1::2]
N = ns[0] * ns[1] * ns[2]
x = sum(c * (N // n) * pow(N // n, -1, n) for n, c in zip(ns, cs)) % N    # CRT by hand
m, exact = iroot(x, 3)
print(f"    CRT modulus {N.bit_length()} bits, exact cube root: {exact}", file=sys.stderr)
print(int(m).to_bytes((int(m).bit_length() + 7) // 8, "big").decode())
PY
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
```
<!-- END demo-kali s33 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s33 -->
```text
$ bash solves/s33_hastad.sh
CRT modulus 1534 bits, exact cube root: True
FLAG{crt_then_cube_root}
[+] FLAG: FLAG{crt_then_cube_root}
```
<!-- END demo-kali-output s33 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Using only two ciphertexts with e = 3 (need three).
- Non-coprime moduli breaking CRT.

### Advanced techniques and variations

- Franklin–Reiter related-message attack (two related messages, same n).

## Quick reference

| Clue / situation | First action |
|---|---|
| e ciphertexts, same m, e small | CRT + e-th root |
