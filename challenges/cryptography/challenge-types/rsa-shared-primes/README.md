# RSA: shared primes across keys (GCD)

> **Category:** Cryptography · RSA attacks · **Difficulty:** Beginner · **Owner:** P2 · **Lab demo:** `solves/s29_shared_prime.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [RSA basics and small moduli](../rsa-small-modulus/README.md) · [Predictable PRNG seeds (time-based)](../weak-prng-seed/README.md)
> **Practice first:** exercise C29 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Devices with bad randomness at boot generate keys that share a prime. gcd(n1, n2) reveals it instantly, factoring both keys.
- **Objective:** Compute pairwise (or batch) GCDs and factor the target key.
- **Concepts:** Euclid's algorithm, batch GCD (product/remainder trees).
- **Typical difficulty:** Beginner.

## Recognition

- Many RSA public keys (a list, a folder of PEMs, a scan of IoT devices).
- Story mentions embedded devices, low entropy, mass key collection.

## Prerequisites

- gcd is fast even for 4096-bit numbers.
- For thousands of keys, batch GCD avoids n² comparisons.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Python `math.gcd` | Pairwise loop for tens of keys | `gcd(n_target, n_other)` |
| batch-GCD tools (e.g. fastgcd) | Thousands to millions of keys | `fastgcd moduli.txt` (not run here) |
| openssl pkeyutl | Raw RSA decryption once you have p (build a PEM with PyCryptodome `RSA.construct`) | `openssl pkeyutl -decrypt -inkey key.pem -pkeyopt rsa_padding_mode:none -in c.bin` |
| RsaCtfTool | Tries many RSA attacks automatically (not run in this lab) | `RsaCtfTool --publickey key.pub --decryptfile c.bin` |

### Scripts and automation

- Last step on every RSA guide: d = pow(e, −1, (p−1)(q−1)), m = pow(c, d, n) — see [RSA basics](../rsa-small-modulus/README.md)
- `jq -r '.moduli[]' keys.json` streams the moduli to a shell loop

## Solving workflow

1. Collect all moduli.
2. gcd of the target n with every other n; any result > 1 is a prime.
3. q = n / p; decrypt.

**If that fails:**
- No shared primes → check for identical moduli (common modulus) or small factors.

## Worked example (verified in the local lab)

`keys.json`: 20 moduli; the flag is encrypted for index 5.

Challenge files (`public/29/`): `README.txt`, `keys.json`

<!-- BEGIN demo-code s29 -->
_File: `challenges/cryptography/scripts/lab/solves/s29_shared_prime.py`_

```python
"""29 Shared primes: two moduli from a bad RNG share a factor; gcd finds it instantly."""
import json
from math import gcd
from Crypto.Util.number import long_to_bytes
from common import pub, step, show, done, find_flag

k = json.loads(pub("29", "keys.json"))
ns, e, idx = k["moduli"], k["e"], k["encrypted_for_index"]
step("gcd of the victim's modulus with every other modulus (batch-GCD for thousands of keys)")
for j, m in enumerate(ns):
    g = gcd(ns[idx], m)
    if j != idx and g > 1:
        show(f"gcd(n[{idx}], n[{j}])", f"{g.bit_length()}-bit common prime")
        break
p, q = g, ns[idx] // g
d = pow(e, -1, (p - 1) * (q - 1))
pt = long_to_bytes(pow(k["c"], d, ns[idx]))
done(find_flag(pt))
```
<!-- END demo-code s29 -->

Output of the verified run:

<!-- BEGIN demo-output s29 -->
```text
$ python3 solves/s29_shared_prime.py
[*] gcd of the victim's modulus with every other modulus (batch-GCD for thousands of keys)
    gcd(n[5], n[13]): 512-bit common prime
[+] FLAG: FLAG{gcd_finds_shared_primes}
```
<!-- END demo-output s29 -->

**Why it works:** moduli 5 and 13 were generated with the same first prime, so their gcd is that prime.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s29 -->
_File: `challenges/cryptography/scripts/lab/solves/s29_shared_prime.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 29 Shared prime across many keys: gcd of the victim's n with every other n. (For thousands of keys use
# a batch-GCD tool; 20 keys is a plain loop.) Then the same openssl raw decryption as the other RSA labs.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
J=../public/29/keys.json
I=$(jq -r .encrypted_for_index $J); N=$(jq -r ".moduli[$I]" $J); E=$(jq -r .e $J); C=$(jq -r .c $J)
echo "    $(jq '.moduli | length' $J) moduli, ciphertext for index $I"
PP=$(jq -r '.moduli[]' $J | python3 -c "
import sys, math
n = $N
for j, m in enumerate(map(int, sys.stdin)):
    g = math.gcd(n, m)
    if 1 < g < n:
        print(g); print(f'    shares a prime with index {j}', file=sys.stderr); break")
python3 -c "from Crypto.PublicKey import RSA; n,e,p=$N,$E,$PP; q=n//p; print(RSA.construct((n,e,pow(e,-1,(p-1)*(q-1)),p,q)).export_key().decode())" > /tmp/key.pem
openssl rsa -in /tmp/key.pem -check -noout
python3 -c "n,c=$N,$C; print(c.to_bytes((n.bit_length()+7)//8,\"big\").hex())" | xxd -r -p > /tmp/ct.bin
openssl pkeyutl -decrypt -inkey /tmp/key.pem -pkeyopt rsa_padding_mode:none -in /tmp/ct.bin | tr -d '\0' | tee /tmp/pt.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
```
<!-- END demo-kali s29 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s29 -->
```text
$ bash solves/s29_shared_prime.sh
20 moduli, ciphertext for index 5
    shares a prime with index 13
RSA key ok
FLAG{gcd_finds_shared_primes}
[+] FLAG: FLAG{gcd_finds_shared_primes}
```
<!-- END demo-kali-output s29 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Only comparing neighbouring keys.
- Forgetting the target key itself (gcd(n, n) = n is not a factor).

### Advanced techniques and variations

- Real-world 'Mining your Ps and Qs' (2012) found thousands of such keys.
- Same idea for DSA/ECDSA with shared nonces.

## Quick reference

| Clue / situation | First action |
|---|---|
| Many keys | Pairwise gcd |
| Thousands of keys | Batch GCD |
