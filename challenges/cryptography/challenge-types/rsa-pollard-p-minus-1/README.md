# RSA: smooth p−1 (Pollard p−1)

> **Category:** Cryptography · RSA attacks · **Difficulty:** Intermediate · **Owner:** P2 · **Lab demo:** `solves/s34_pollard_pm1.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Discrete log in smooth groups (Pohlig-Hellman)](../discrete-log-pohlig-hellman/README.md) · [RSA: close primes (Fermat factorisation)](../rsa-fermat-factoring/README.md)
> **Practice first:** exercise C34 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** If p−1 has only small prime factors (B-smooth), a^M ≡ 1 (mod p) for M = product of all small prime powers, so gcd(a^M − 1, n) = p.
- **Objective:** Factor n with Pollard's p−1 using a smoothness bound B.
- **Concepts:** Fermat's little theorem, smooth numbers.
- **Typical difficulty:** Intermediate.

## Recognition

- Prime generation code that multiplies small primes and adds 1.
- Normal-looking n where Fermat and factordb fail.
- Hint words: 'smooth', 'fast prime generation'.

## Prerequisites

- a^(p−1) ≡ 1 mod p, and also a^M ≡ 1 when (p−1) | M.
- Choose B ≥ largest prime factor of p−1.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Python + sympy `primerange` | Simple stage-1 loop | see the worked example |
| sympy `pollard_pm1` | Library version | `pollard_pm1(n, B=2**16)` |
| yafu / GMP-ECM | P−1 and ECM with stage 2 | `ecm -pm1 1e6 < n.txt` |
| openssl pkeyutl | Raw RSA decryption once you have p (build a PEM with PyCryptodome `RSA.construct`) | `openssl pkeyutl -decrypt -inkey key.pem -pkeyopt rsa_padding_mode:none -in c.bin` |
| RsaCtfTool | Tries many RSA attacks automatically (not run in this lab) | `RsaCtfTool --publickey key.pub --decryptfile c.bin` |

### Scripts and automation

- Last step on every RSA guide: d = pow(e, −1, (p−1)(q−1)), m = pow(c, d, n) — see [RSA basics](../rsa-small-modulus/README.md)

## Solving workflow

1. Pick B (start 2^16, double if needed).
2. a = 2; for each prime q < B: a = a^(q^k) mod n with q^k ≤ some bound.
3. g = gcd(a − 1, n): 1 → increase B; n → lower B or change a; otherwise p.
4. Decrypt.

**If that fails:**
- p+1 smooth → Williams p+1.
- Neither → ECM (works on any smallish factor of p).

## Worked example (verified in the local lab)

`pub.json`: 1024-bit n where p−1 = 2 × (product of 16-bit primes).

Challenge files (`public/34/`): `README.txt`, `pub.json`

<!-- BEGIN demo-code s34 -->
_File: `challenges/cryptography/scripts/lab/solves/s34_pollard_pm1.py`_

```python
"""34 Pollard's p-1: if p-1 has only small factors (B-smooth), then a^M = 1 mod p for M = product
of all small prime powers, and gcd(a^M - 1, n) reveals p."""
import json
from math import gcd, log
from sympy import primerange
from Crypto.Util.number import long_to_bytes
from common import pub, step, show, done, find_flag

k = json.loads(pub("34", "pub.json"))
n, e, c = k["n"], k["e"], k["c"]
B = 2**16
step(f"a = 2^M mod n for M = product of prime powers <= 2^520 over primes < {B}")
a = 2
for q in primerange(2, B):
    a = pow(a, q ** int(520 * log(2) / log(q) // 20 + 1), n)     # a few powers of each prime are plenty
p = gcd(a - 1, n)
show("gcd", f"{p.bit_length()}-bit factor" if 1 < p < n else p)
q = n // p
d = pow(e, -1, (p - 1) * (q - 1))
done(find_flag(long_to_bytes(pow(c, d, n))))
```
<!-- END demo-code s34 -->

Output of the verified run:

<!-- BEGIN demo-output s34 -->
```text
$ python3 solves/s34_pollard_pm1.py
[*] a = 2^M mod n for M = product of prime powers <= 2^520 over primes < 65536
    gcd: 501-bit factor
[+] FLAG: FLAG{smooth_p_minus_one}
```
<!-- END demo-output s34 -->

**Why it works:** every prime factor of p−1 is below 2^16, so M is a multiple of p−1 and a^M − 1 shares the factor p with n.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s34 -->
_File: `challenges/cryptography/scripts/lab/solves/s34_pollard_pm1.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 34 Pollard p-1 (p-1 is smooth): a = 2^(product of small prime powers) mod n, then gcd(a-1, n) = p.
# Equivalent Kali tool, not run in this lab: RsaCtfTool --attack pollard_p_1.
# Last step on every RSA lab: build a private key PEM from p, then openssl decrypts with no padding.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
J=../public/34/pub.json
N=$(jq -r .n $J); E=$(jq -r .e $J); C=$(jq -r .c $J)
echo "    n: $(python3 -c "print(($N).bit_length())") bits, e = $E"
PP=$(python3 - "$N" <<'PY'
import sys
from gmpy2 import isqrt, is_square, iroot
n = int(sys.argv[1])
from math import gcd
from sympy import primerange
a = 2
for q in primerange(2, 2**16):
    a = pow(a, q ** 2, n)                   # q^2 covers primes that appear twice in p-1
print(gcd(a - 1, n))
PY
)
echo "    p = ${PP:0:30}..."
python3 -c "from Crypto.PublicKey import RSA; n,e,p=$N,$E,$PP; q=n//p; print(RSA.construct((n,e,pow(e,-1,(p-1)*(q-1)),p,q)).export_key().decode())" > /tmp/key.pem
openssl rsa -in /tmp/key.pem -check -noout
python3 -c "n,c=$N,$C; print(c.to_bytes((n.bit_length()+7)//8,\"big\").hex())" | xxd -r -p > /tmp/ct.bin
openssl pkeyutl -decrypt -inkey /tmp/key.pem -pkeyopt rsa_padding_mode:none -in /tmp/ct.bin | tr -d '\0' | tee /tmp/pt.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
```
<!-- END demo-kali s34 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s34 -->
```text
$ bash solves/s34_pollard_pm1.sh
n: 1012 bits, e = 65537
    p = 341370461404546267099475118871...
RSA key ok
FLAG{smooth_p_minus_one}
[+] FLAG: FLAG{smooth_p_minus_one}
```
<!-- END demo-kali-output s34 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Exponent too small for repeated prime factors (use powers of each prime).
- Taking gcd(a, n) instead of gcd(a − 1, n).

### Advanced techniques and variations

- Stage 2 (one larger prime allowed) extends the reach cheaply.
- The same smoothness breaks discrete logs: [Pohlig-Hellman](../discrete-log-pohlig-hellman/README.md).

## Quick reference

| Clue / situation | First action |
|---|---|
| Keygen multiplies small primes | Pollard p−1 |
| gcd = n | Lower B or different base |
