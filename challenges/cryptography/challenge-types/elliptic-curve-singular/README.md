# Elliptic curves: singular curves

> **Category:** Cryptography · Public key · **Difficulty:** Intermediate → Advanced · **Owner:** P2 · **Lab demo:** `solves/s22_singular_curve.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Discrete log in smooth groups (Pohlig-Hellman)](../discrete-log-pohlig-hellman/README.md) · [Diffie-Hellman with unchecked public keys](../diffie-hellman-invalid-key/README.md)
> **Practice first:** exercise C22 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** A 'curve' y² = x³ + ax + b with discriminant 4a³ + 27b² = 0 is singular: its points form a group that maps to simple groups (addition or multiplication mod p), where the discrete log is easy.
- **Objective:** Recover a and b, detect the singularity, map the points and solve the discrete log Q = d·P.
- **Concepts:** Curve parameters from points, discriminant, cusp vs. node, group isomorphisms.
- **Typical difficulty:** Intermediate → Advanced.

## Recognition

- Curve parameters missing or 'lost'; only p and some points are given.
- Recovered a, b give discriminant 0.
- Q = d·P with d needed as the key.

## Prerequisites

- Two points give two linear equations in a and b.
- Cusp (y² = x³): (x, y) ↦ x/y maps to (GF(p), +), so d = φ(Q)/φ(P).
- Node (y² = x²(x−α)): maps to GF(p)* (or GF(p²)*), then a finite-field discrete log.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| SageMath | Number theory, curves, discrete logs, lattices | `discrete_log(Mod(h, p), Mod(g, p))` |
| Python | Recover a, b and apply the cusp map | see the worked example |
| openssl enc | Decrypt AES/DES with a recovered key from the terminal | `openssl enc -d -aes-256-cbc -K <hex> -iv <hex> -in ct.bin` |

### Scripts and automation

- Lab helper `solves/common.py`: `try_key(key, iv_ct)` decrypts IV‖AES-CBC and returns the flag or `None` (a wrong key almost always fails the padding check)

## Solving workflow

1. Solve for a and b from two points.
2. Compute 4a³ + 27b² mod p. Non-zero → a real curve; check other weaknesses (smooth order, anomalous).
3. Zero → factor x³ + ax + b: triple root = cusp, double root = node. Shift x so the singular point is at (0, 0).
4. Apply the map and solve the easy discrete log; derive the key.

**If that fails:**
- Order of a proper curve is smooth → Pohlig-Hellman in Sage (`E.order()`, `discrete_log`).
- Anomalous curve (order = p) → Smart's attack (Sage scripts exist).

## Worked example (verified in the local lab)

`challenge.json` holds p, P, Q = d·P and the flag encrypted with key SHA-256(str(d)); a and b are 'lost'.

Challenge files (`public/22/`): `README.txt`, `challenge.json`

<!-- BEGIN demo-code s22 -->
_File: `challenges/cryptography/scripts/lab/solves/s22_singular_curve.py`_

```python
"""22 Singular "elliptic" curve: recover a and b from the two points; a = b = 0 gives the cusp
y^2 = x^3, whose group maps to (GF(p), +) by (x, y) -> x/y. There the discrete log is a division."""
import hashlib
import json
from common import pub, step, show, done, try_key

c = json.loads(pub("22", "challenge.json"))
p, (xP, yP), (xQ, yQ) = c["p"], c["P"], c["Q"]
step("Two points on y^2 = x^3 + ax + b give two linear equations in a and b")
a = ((yP**2 - xP**3) - (yQ**2 - xQ**3)) * pow(xP - xQ, -1, p) % p
b = (yP**2 - xP**3 - a * xP) % p
show("a, b", f"{a}, {b}")
show("discriminant 4a^3 + 27b^2 mod p", (4 * a**3 + 27 * b**2) % p)
step("Discriminant 0 and a = b = 0: cusp. phi(x, y) = x / y turns point addition into addition mod p")
phi = lambda x, y: x * pow(y, -1, p) % p
d = phi(xQ, yQ) * pow(phi(xP, yP), -1, p) % p
show("d", d)
done(try_key(hashlib.sha256(str(d).encode()).digest(), bytes.fromhex(c["flag_enc"])))
```
<!-- END demo-code s22 -->

Output of the verified run:

<!-- BEGIN demo-output s22 -->
```text
$ python3 solves/s22_singular_curve.py
[*] Two points on y^2 = x^3 + ax + b give two linear equations in a and b
    a, b: 0, 0
    discriminant 4a^3 + 27b^2 mod p: 0
[*] Discriminant 0 and a = b = 0: cusp. phi(x, y) = x / y turns point addition into addition mod p
    d: 271408535759237705527355015533539228574688932360524476771789
[+] FLAG: FLAG{singular_curve_is_not_a_curve}
```
<!-- END demo-output s22 -->

**Why it works:** the recovered a and b are both 0, the cusp y² = x³. Its group is isomorphic to addition mod p, so d is a single modular division.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s22 -->
_File: `challenges/cryptography/scripts/lab/solves/s22_singular_curve.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 22 Singular curve: the algebra (recover a, b; map the cusp to addition) is a few python3 lines;
# openssl then decrypts with key = SHA-256(str(d)).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
J=../public/22/challenge.json
d=$(python3 - $J <<'PY'
import json, sys
c = json.load(open(sys.argv[1])); p, (xP, yP), (xQ, yQ) = c["p"], c["P"], c["Q"]
a = ((yP**2 - xP**3) - (yQ**2 - xQ**3)) * pow(xP - xQ, -1, p) % p
b = (yP**2 - xP**3 - a * xP) % p
assert a == b == 0, (a, b)                       # y^2 = x^3: a cusp
phi = lambda x, y: x * pow(y, -1, p) % p          # cusp group -> (GF(p), +)
print(phi(xQ, yQ) * pow(phi(xP, yP), -1, p) % p)
PY
)
echo "    a = b = 0 (cusp), d = $d"
F=$(jq -r .flag_enc $J); key=$(printf %s "$d" | sha256sum | cut -d' ' -f1)
printf %s "${F:32}" | xxd -r -p | openssl enc -d -aes-256-cbc -K "$key" -iv "${F:0:32}" | tee /tmp/c22.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/c22.txt | head -1)"
```
<!-- END demo-kali s22 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s22 -->
```text
$ bash solves/s22_singular_curve.sh
a = b = 0 (cusp), d = 271408535759237705527355015533539228574688932360524476771789
FLAG{singular_curve_is_not_a_curve}
[+] FLAG: FLAG{singular_curve_is_not_a_curve}
```
<!-- END demo-kali-output s22 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Applying the cusp map without shifting the singular point to the origin.
- Using the node map on a cusp.

### Advanced techniques and variations

- MOV attack: small embedding degree moves the ECDLP to a finite field.
- Invalid-curve attacks against servers that don't check points are on the curve.

## Quick reference

| Clue / situation | First action |
|---|---|
| Curve params missing | Recover a, b from two points |
| Discriminant 0 | Cusp: x/y; node: (y+αx)/(y−αx) |
