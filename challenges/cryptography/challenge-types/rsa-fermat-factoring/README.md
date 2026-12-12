# RSA: close primes (Fermat factorisation)

> **Category:** Cryptography · RSA attacks · **Difficulty:** Beginner → Intermediate · **Owner:** P2 · **Lab demo:** `solves/s28_fermat.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [RSA basics and small moduli](../rsa-small-modulus/README.md) · [RSA: smooth p−1 (Pollard p−1)](../rsa-pollard-p-minus-1/README.md)
> **Practice first:** exercise C28 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** If p and q are very close, n = a² − b² with a just above √n and small b. Fermat's method finds them in a few steps even for 1024-bit n.
- **Objective:** Factor n by searching a = ⌈√n⌉, ⌈√n⌉+1, … until a² − n is a perfect square.
- **Concepts:** Difference of squares, integer square roots.
- **Typical difficulty:** Beginner → Intermediate.

## Recognition

- Key generation code like `q = next_prime(p)` or `q = next_prime(p + small)`.
- Top half of the digits of √n squared nearly equals n.
- RsaCtfTool's fermat attack succeeds quickly.

## Prerequisites

- (a−b)(a+b) = a² − b² with a = (p+q)/2, b = (q−p)/2.
- Steps needed ≈ (q−p)² / (8√n): tiny when |q−p| ≪ n^(1/4).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| gmpy2 | Fast `isqrt`, `iroot`, `is_square` on huge integers | `gmpy2.iroot(c, 3)` |
| openssl pkeyutl | Raw RSA decryption once you have p (build a PEM with PyCryptodome `RSA.construct`) | `openssl pkeyutl -decrypt -inkey key.pem -pkeyopt rsa_padding_mode:none -in c.bin` |
| RsaCtfTool | Tries many RSA attacks automatically (not run in this lab) | `RsaCtfTool --publickey key.pub --decryptfile c.bin` |
| yafu | Tries Fermat among other methods | `yafu "factor(<n>)"` |

### Scripts and automation

- Last step on every RSA guide: d = pow(e, −1, (p−1)(q−1)), m = pow(c, d, n) — see [RSA basics](../rsa-small-modulus/README.md)

## Solving workflow

1. a = isqrt(n) + 1.
2. While a² − n is not a square: a += 1.
3. b = isqrt(a² − n); p = a − b, q = a + b; check p·q = n.
4. Compute d and decrypt.

**If that fails:**
- No square after ~10⁶ steps → primes not close; try other RSA guides.
- p and q close in ratio (q ≈ k·p): Fermat on k·n (Lehman's method).

## Worked example (verified in the local lab)

`pub.json`: 1024-bit n where q is the next prime after p plus a 200-bit offset.

Challenge files (`public/28/`): `README.txt`, `pub.json`

<!-- BEGIN demo-code s28 -->
_File: `challenges/cryptography/scripts/lab/solves/s28_fermat.py`_

```python
"""28 Fermat factorisation: p and q are close (|p - q| ~ 2^200 for 512-bit primes), so
n = a^2 - b^2 with a just above sqrt(n). Try a = ceil(sqrt(n)), a+1, ... until a^2 - n is a square."""
import json
from gmpy2 import isqrt, is_square
from Crypto.Util.number import long_to_bytes
from common import pub, step, show, done, find_flag

k = json.loads(pub("28", "pub.json"))
n, e, c = k["n"], k["e"], k["c"]
a = isqrt(n) + 1
for i in range(1, 10**6):
    b2 = a * a - n
    if is_square(b2):
        break
    a += 1
b = isqrt(b2)
p, q = int(a - b), int(a + b)
show("iterations", i)
show("p", p)
assert p * q == n
d = pow(e, -1, (p - 1) * (q - 1))
pt = long_to_bytes(pow(c, d, n))
done(find_flag(pt))
```
<!-- END demo-code s28 -->

Output of the verified run:

<!-- BEGIN demo-output s28 -->
```text
$ python3 solves/s28_fermat.py
iterations: 1
    p: 10777311393930774844342091277586676270759747802464881930699898476285255212692867606581106626160445515572825408960202679253998597196544752281187787312528363
[+] FLAG: FLAG{close_primes_fermat_wins}
```
<!-- END demo-output s28 -->

**Why it works:** |q − p| is about 2^200, far below n^(1/4) ≈ 2^256, so the very first a already works.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s28 -->
_File: `challenges/cryptography/scripts/lab/solves/s28_fermat.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 28 Fermat factorisation (p and q close together): walk a up from sqrt(n) until a^2 - n is a square.
# Equivalent Kali tool, not run in this lab: RsaCtfTool --attack fermat.
# Last step on every RSA lab: build a private key PEM from p, then openssl decrypts with no padding.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
J=../public/28/pub.json
N=$(jq -r .n $J); E=$(jq -r .e $J); C=$(jq -r .c $J)
echo "    n: $(python3 -c "print(($N).bit_length())") bits, e = $E"
PP=$(python3 - "$N" <<'PY'
import sys
from gmpy2 import isqrt, is_square, iroot
n = int(sys.argv[1])
a = isqrt(n) + 1
while not is_square(a * a - n):
    a += 1
print(a - isqrt(a * a - n))
PY
)
echo "    p = ${PP:0:30}..."
python3 -c "from Crypto.PublicKey import RSA; n,e,p=$N,$E,$PP; q=n//p; print(RSA.construct((n,e,pow(e,-1,(p-1)*(q-1)),p,q)).export_key().decode())" > /tmp/key.pem
openssl rsa -in /tmp/key.pem -check -noout
python3 -c "n,c=$N,$C; print(c.to_bytes((n.bit_length()+7)//8,\"big\").hex())" | xxd -r -p > /tmp/ct.bin
openssl pkeyutl -decrypt -inkey /tmp/key.pem -pkeyopt rsa_padding_mode:none -in /tmp/ct.bin | tr -d '\0' | tee /tmp/pt.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
```
<!-- END demo-kali s28 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s28 -->
```text
$ bash solves/s28_fermat.sh
n: 1024 bits, e = 65537
    p = 107773113939307748443420912775...
RSA key ok
FLAG{close_primes_fermat_wins}
[+] FLAG: FLAG{close_primes_fermat_wins}
```
<!-- END demo-kali-output s28 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Starting at isqrt(n) when n is not a square (fine, but check a² − n ≥ 0).
- Using float `math.sqrt` on big integers (precision loss).

### Advanced techniques and variations

- Coppersmith with half the bits of p known.
- Batch: check every given key with Fermat before anything slower.

## Quick reference

| Clue / situation | First action |
|---|---|
| `next_prime(p)` in keygen | Fermat |
| √n·√n ≈ n in top digits | Fermat |
