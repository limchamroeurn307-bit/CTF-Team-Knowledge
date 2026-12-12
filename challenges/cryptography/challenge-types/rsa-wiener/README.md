# RSA: small private exponent (Wiener)

> **Category:** Cryptography · RSA attacks · **Difficulty:** Intermediate · **Owner:** P2 · **Lab demo:** `solves/s32_wiener.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [RSA basics and small moduli](../rsa-small-modulus/README.md) · [RSA: close primes (Fermat factorisation)](../rsa-fermat-factoring/README.md)
> **Practice first:** exercise C32 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** If d < n^(1/4)/3, the fraction k/d appears among the continued-fraction convergents of e/n, so d is recovered from the public key alone.
- **Objective:** Test each convergent of e/n as k/d until one gives a valid φ(n) and integer p, q.
- **Concepts:** Continued fractions, convergents, quadratic formula.
- **Typical difficulty:** Intermediate.

## Recognition

- e is huge (close to n in size) instead of 65537.
- Story: 'small d for fast decryption on a smart card'.

## Prerequisites

- e·d = 1 + k·φ(n), so e/n ≈ k/d.
- From φ: p + q = n − φ + 1, then p, q are the roots of x² − (p+q)x + n.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Python | Convergents + quadratic check | see the worked example |
| RsaCtfTool | Tries many RSA attacks automatically (not run in this lab) | `RsaCtfTool --publickey key.pub --decryptfile c.bin` |
| SageMath | Number theory, curves, discrete logs, lattices | `discrete_log(Mod(h, p), Mod(g, p))` |

### Scripts and automation

- Last step on every RSA guide: d = pow(e, −1, (p−1)(q−1)), m = pow(c, d, n) — see [RSA basics](../rsa-small-modulus/README.md)

## Solving workflow

1. Compute the continued-fraction expansion of e/n and its convergents k/d.
2. For each: skip if (e·d − 1) % k ≠ 0; φ = (e·d − 1)/k.
3. s = n − φ + 1; check s² − 4n is a perfect square.
4. Decrypt with that d.

**If that fails:**
- d slightly larger (up to n^0.292) → Boneh–Durfee lattice attack in Sage.

## Worked example (verified in the local lab)

`pub.json`: 1024-bit n with a 240-bit private exponent.

Challenge files (`public/32/`): `README.txt`, `pub.json`

<!-- BEGIN demo-code s32 -->
_File: `challenges/cryptography/scripts/lab/solves/s32_wiener.py`_

```python
"""32 Wiener's attack: d < n^(1/4)/3, so k/d appears among the continued-fraction convergents of e/n.
For each convergent, compute phi = (e*d - 1)/k and check that it gives integer p, q."""
import json
from gmpy2 import isqrt, is_square
from Crypto.Util.number import long_to_bytes
from common import pub, step, show, done, find_flag

k = json.loads(pub("32", "pub.json"))
n, e, c = k["n"], k["e"], k["c"]
show("e size", f"{e.bit_length()} bits (huge e is the hint for a small d)")


def convergents(a, b):
    h0, h1, k0, k1 = 0, 1, 1, 0
    while b:
        q = a // b
        a, b = b, a - q * b
        h0, h1 = h1, q * h1 + h0
        k0, k1 = k1, q * k1 + k0
        yield h1, k1                                   # (numerator, denominator) = (k, d) candidates


for i, (kk, d) in enumerate(convergents(e, n)):
    if kk == 0 or (e * d - 1) % kk:
        continue
    phi = (e * d - 1) // kk
    s = n - phi + 1                                    # p + q
    disc = s * s - 4 * n
    if disc >= 0 and is_square(disc):
        show(f"convergent #{i}", f"d = {d} ({d.bit_length()} bits)")
        break
done(find_flag(long_to_bytes(pow(c, d, n))))
```
<!-- END demo-code s32 -->

Output of the verified run:

<!-- BEGIN demo-output s32 -->
```text
$ python3 solves/s32_wiener.py
e size: 1022 bits (huge e is the hint for a small d)
    convergent #141: d = 1647076973752548541448954592404099473715041898237953520212338550157348623 (240 bits)
[+] FLAG: FLAG{continued_fractions_find_small_d}
```
<!-- END demo-output s32 -->

**Why it works:** 240 bits is below n^(1/4) = 256 bits, inside Wiener's bound, so the right convergent appears early.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s32 -->
_File: `challenges/cryptography/scripts/lab/solves/s32_wiener.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 32 Wiener's attack (huge e = small d): continued-fraction convergents k/d of e/n; the right one gives
# integer p, q. Equivalent Kali tool, not run in this lab: RsaCtfTool --attack wiener.
# Last step on every RSA lab: build a private key PEM from p, then openssl decrypts with no padding.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
J=../public/32/pub.json
N=$(jq -r .n $J); E=$(jq -r .e $J); C=$(jq -r .c $J)
echo "    n: $(python3 -c "print(($N).bit_length())") bits, e = $E"
PP=$(python3 - "$N" <<'PY'
import sys
from gmpy2 import isqrt, is_square, iroot
n = int(sys.argv[1])
import json
e = json.load(open("../public/32/pub.json"))["e"]
a, b, h0, h1, k0, k1 = e, n, 0, 1, 1, 0
while b:
    t = a // b; a, b = b, a - t * b
    h0, h1, k0, k1 = h1, t * h1 + h0, k1, t * k1 + k0       # convergent h1/k1 = k/d
    if h1 and (e * k1 - 1) % h1 == 0:
        s = n - (e * k1 - 1) // h1 + 1                       # p + q
        D = s * s - 4 * n
        if D >= 0 and is_square(D):
            print((s - isqrt(D)) // 2); break
PY
)
echo "    p = ${PP:0:30}..."
python3 -c "from Crypto.PublicKey import RSA; n,e,p=$N,$E,$PP; q=n//p; print(RSA.construct((n,e,pow(e,-1,(p-1)*(q-1)),p,q)).export_key().decode())" > /tmp/key.pem
openssl rsa -in /tmp/key.pem -check -noout
python3 -c "n,c=$N,$C; print(c.to_bytes((n.bit_length()+7)//8,\"big\").hex())" | xxd -r -p > /tmp/ct.bin
openssl pkeyutl -decrypt -inkey /tmp/key.pem -pkeyopt rsa_padding_mode:none -in /tmp/ct.bin | tr -d '\0' | tee /tmp/pt.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
```
<!-- END demo-kali s32 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s32 -->
```text
$ bash solves/s32_wiener.sh
n: 1023 bits, e = 32076843917057902752531208653012191316462737099481114762479672706947945975605353846618774209707343173467490102458446117894072849772592142014251000024121415748464441707145966569128569624655610007802746308573020146528052974209088845695864752087487052367792300935517242384974939651558525266544133453258747489411
    p = 702346617809715610356859672328...
RSA key ok
FLAG{continued_fractions_find_small_d}
[+] FLAG: FLAG{continued_fractions_find_small_d}
```
<!-- END demo-kali-output s32 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Skipping the first convergents (k = 0).
- Not checking the discriminant is a perfect square (false positives).

### Advanced techniques and variations

- Boneh–Durfee (d < n^0.292).
- Partial key exposure with known bits of d.

## Quick reference

| Clue / situation | First action |
|---|---|
| Huge e | Wiener |
| Wiener fails, e still huge | Boneh–Durfee |
