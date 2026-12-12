# RSA: common modulus attack

> **Category:** Cryptography · RSA attacks · **Difficulty:** Intermediate · **Owner:** P2 · **Lab demo:** `solves/s31_common_modulus.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [RSA basics and small moduli](../rsa-small-modulus/README.md) · [RSA: Håstad broadcast attack](../rsa-hastad-broadcast/README.md)
> **Practice first:** exercise C31 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** The same message encrypted under the same n with two coprime exponents can be recovered without factoring: Bézout coefficients combine the ciphertexts into m.
- **Objective:** Find s1, s2 with s1·e1 + s2·e2 = 1 and compute c1^s1 · c2^s2 mod n.
- **Concepts:** Extended Euclid, modular inverses for negative exponents.
- **Typical difficulty:** Intermediate.

## Recognition

- Two (e, c) pairs with identical n.
- Story: two users share one modulus.

## Prerequisites

- gcd(e1, e2) must be 1.
- A negative exponent means the inverse: c^(−k) = (c⁻¹)^k mod n.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Python | `pow` accepts negative exponents mod n (3.8+) | `pow(c1, s1, n) * pow(c2, s2, n) % n` |
| sympy `gcdex` | Bézout coefficients | `gcdex(e1, e2)` |
| RsaCtfTool | Tries many RSA attacks automatically (not run in this lab) | `RsaCtfTool --publickey key.pub --decryptfile c.bin` |

### Scripts and automation

- Extended Euclid in 6 lines is in the Kali solution (no library needed)

## Solving workflow

1. Check n1 == n2 and gcd(e1, e2) = 1.
2. (g, s1, s2) = egcd(e1, e2).
3. m = c1^s1 · c2^s2 mod n.
4. Convert to bytes.

**If that fails:**
- gcd(e1, e2) = g > 1 → you get m^g; take an integer g-th root if small.
- Shared n and one private key known → factor n from (e, d) and decrypt everything.

## Worked example (verified in the local lab)

`two_ciphertexts.json`: one n, e1 = 17, e2 = 65537, and the same flag under both.

Challenge files (`public/31/`): `README.txt`, `two_ciphertexts.json`

<!-- BEGIN demo-code s31 -->
_File: `challenges/cryptography/scripts/lab/solves/s31_common_modulus.py`_

```python
"""31 Common modulus: same m, same n, coprime e1, e2. Bezout: s1*e1 + s2*e2 = 1, so
c1^s1 * c2^s2 = m^(s1*e1 + s2*e2) = m (negative exponents via modular inverses)."""
import json
from sympy import gcdex
from Crypto.Util.number import long_to_bytes
from common import pub, show, done, find_flag

k = json.loads(pub("31", "two_ciphertexts.json"))
n = k["n"]
s1, s2, g = (int(x) for x in gcdex(k["e1"], k["e2"]))
show("Bezout", f"{s1}*{k['e1']} + {s2}*{k['e2']} = {g}")
m = pow(k["c1"], s1, n) * pow(k["c2"], s2, n) % n          # Python handles negative exponents with inverses
done(find_flag(long_to_bytes(m)))
```
<!-- END demo-code s31 -->

Output of the verified run:

<!-- BEGIN demo-output s31 -->
```text
$ python3 solves/s31_common_modulus.py
Bezout: 30841*17 + -8*65537 = 1
[+] FLAG: FLAG{bezout_breaks_common_modulus}
```
<!-- END demo-output s31 -->

**Why it works:** m^(s1·e1 + s2·e2) = m¹ because the exponents combine linearly.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s31 -->
_File: `challenges/cryptography/scripts/lab/solves/s31_common_modulus.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 31 Common modulus: same n, coprime e1 and e2. Bezout s1*e1 + s2*e2 = 1, so c1^s1 * c2^s2 = m.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
J=../public/31/two_ciphertexts.json
python3 - $(jq -r '.n, .e1, .c1, .e2, .c2' $J) <<'PY' | tee /tmp/pt.txt
import sys
n, e1, c1, e2, c2 = map(int, sys.argv[1:])
def egcd(a, b):
    if b == 0:
        return a, 1, 0
    g, x, y = egcd(b, a % b)
    return g, y, x - (a // b) * y
g, s1, s2 = egcd(e1, e2)
print(f"    {s1}*{e1} + {s2}*{e2} = {g}", file=sys.stderr)
m = pow(c1, s1, n) * pow(c2, s2, n) % n           # negative exponent = modular inverse (Python 3.8+)
print(m.to_bytes((m.bit_length() + 7) // 8, "big").decode())
PY
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
```
<!-- END demo-kali s31 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s31 -->
```text
$ bash solves/s31_common_modulus.sh
30841*17 + -8*65537 = 1
FLAG{bezout_breaks_common_modulus}
[+] FLAG: FLAG{bezout_breaks_common_modulus}
```
<!-- END demo-kali-output s31 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Python < 3.8 refuses negative exponents in `pow`: invert c first.
- Mixing up which s goes with which c.

### Advanced techniques and variations

- Knowing any (e, d) pair for n lets you factor n (probabilistic algorithm).

## Quick reference

| Clue / situation | First action |
|---|---|
| Same n, two e, same m | Bézout + multiply |
