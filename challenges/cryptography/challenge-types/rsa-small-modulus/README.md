# RSA basics and small moduli

> **Category:** Cryptography · Public key · **Difficulty:** Beginner · **Owner:** P2 · **Lab demo:** `solves/s20_small_rsa.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [RSA: close primes (Fermat factorisation)](../rsa-fermat-factoring/README.md) · [RSA: shared primes across keys (GCD)](../rsa-shared-primes/README.md) · [RSA: smooth p−1 (Pollard p−1)](../rsa-pollard-p-minus-1/README.md)
> **Practice first:** exercise C20 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** RSA security rests on factoring n = p·q. When n is small (under ~300 bits) or already in factordb, factor it and compute the private key.
- **Objective:** Factor n, compute d = e⁻¹ mod φ(n), decrypt c.
- **Concepts:** φ(n) = (p−1)(q−1), modular inverse, `pow(c, d, n)`, integer ↔ bytes.
- **Typical difficulty:** Beginner; the foundation for every RSA attack guide.

## Recognition

- Values `n`, `e`, `c` (often `e = 65537`) in JSON/text or a PEM public key.
- `n` has fewer than ~100 digits.
- Several ciphertexts for the same key (just decrypt each).

## Prerequisites

- RSA: c = m^e mod n, m = c^d mod n.
- Python ints are arbitrary size; `pow(e, -1, phi)` is the inverse (3.8+).
- `long_to_bytes(m)` / `m.to_bytes(len, 'big')`.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| GNU `factor` | Factors up to ~128-bit numbers instantly from the shell | `factor <n>` |
| sympy / yafu / msieve | Larger n (yafu/msieve: up to ~100 digits in minutes) | `sympy.factorint(n)` |
| factordb.com | n already factored by someone | search n |
| openssl rsa | Read n and e from a PEM key | `openssl rsa -pubin -in key.pub -text -noout` |
| RsaCtfTool | Tries many RSA attacks automatically (not run in this lab) | `RsaCtfTool --publickey key.pub --decryptfile c.bin` |

### Scripts and automation

- `jq -r .n file.json` pulls a big integer out of JSON for shell tools

## Solving workflow

1. Get n, e, c as integers (PEM → `openssl rsa -pubin -text`, or PyCryptodome `RSA.import_key`).
2. Check the size of n: small → factor directly; large → check factordb and the specific RSA attack guides.
3. φ = (p−1)(q−1); d = pow(e, −1, φ).
4. m = pow(c, d, n); convert to bytes.

**If that fails:**
- n factors into more than two primes: φ = Π(pᵢ−1) still works.
- n is prime (bad challenge design or trick): φ = n−1.

## Worked example (verified in the local lab)

`pubkey_and_ciphertexts.json`: an 88-bit modulus and the flag encrypted in several chunks.

Challenge files (`public/20/`): `README.txt`, `pubkey_and_ciphertexts.json`

<!-- BEGIN demo-code s20 -->
_File: `challenges/cryptography/scripts/lab/solves/s20_small_rsa.py`_

```python
"""20 Small RSA modulus: n is 88 bits, so factoring it is instant; then compute d and decrypt."""
import json
from Crypto.Util.number import long_to_bytes
from sympy import factorint
from common import pub, step, show, done, find_flag

d = json.loads(pub("20", "pubkey_and_ciphertexts.json"))
n, e = d["n"], d["e"]
show("n", f"{n} ({n.bit_length()} bits)")
step("Factor n (sympy factorint; Pollard rho / ECM inside). factordb.com or yafu for bigger n")
p, q = factorint(n)
show("p, q", f"{p}, {q}")
dd = pow(e, -1, (p - 1) * (q - 1))
pt = b"".join(long_to_bytes(pow(c, dd, n)) for c in d["c"])
show("plaintext", pt)
done(find_flag(pt))
```
<!-- END demo-code s20 -->

Output of the verified run:

<!-- BEGIN demo-output s20 -->
```text
$ python3 solves/s20_small_rsa.py
n: 149606237781104446390956923 (87 bits)
[*] Factor n (sympy factorint; Pollard rho / ECM inside). factordb.com or yafu for bigger n
    p, q: 14853259550699, 10072283276977
    plaintext: b'FLAG{small_n_factors_fast}'
[+] FLAG: FLAG{small_n_factors_fast}
```
<!-- END demo-output s20 -->

**Why it works:** an 88-bit n has two ~44-bit primes; Pollard rho (inside `factor`/sympy) finds them in milliseconds.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s20 -->
_File: `challenges/cryptography/scripts/lab/solves/s20_small_rsa.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 20 Small RSA modulus on Kali: jq pulls n, GNU factor splits the 88-bit n, python3 does d = e^-1 mod phi.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
J=../public/20/pubkey_and_ciphertexts.json
n=$(jq -r .n $J); e=$(jq -r .e $J)
read -r _ p q < <(factor "$n")
echo "    n = $n = $p x $q"
python3 - "$n" "$e" "$p" "$q" $(jq -r '.c[]' $J) <<'PY' | tee /tmp/c20.txt
import sys
n, e, p, q, *cs = map(int, sys.argv[1:])
d = pow(e, -1, (p - 1) * (q - 1))
print(b"".join(pow(c, d, n).to_bytes((n.bit_length() + 7) // 8, "big").lstrip(b"\0") for c in cs).decode())
PY
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/c20.txt | head -1)"
```
<!-- END demo-kali s20 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s20 -->
```text
$ bash solves/s20_small_rsa.sh
n = 149606237781104446390956923 = 10072283276977 x 14853259550699
FLAG{small_n_factors_fast}
[+] FLAG: FLAG{small_n_factors_fast}
```
<!-- END demo-kali-output s20 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Using `int(x)` on hex strings without base 16.
- Losing leading zero bytes when converting m to bytes (rare for text).
- Using (p−1)(q−1) when p == q (then φ = p(p−1)).

### Advanced techniques and variations

- Unbalanced primes or special structure: check every RSA attack guide in this category.
- Multi-prime RSA with many small primes: ECM (`sympy.factorint` uses it).

## Quick reference

| Clue / situation | First action |
|---|---|
| n < 100 digits | `factor` / sympy / yafu |
| Any n | Try factordb first |
| p, q known | d = pow(e, -1, (p-1)*(q-1)) |
