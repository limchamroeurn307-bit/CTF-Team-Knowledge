# Discrete log in smooth groups (Pohlig-Hellman)

> **Category:** Cryptography · Discrete log · **Difficulty:** Intermediate · **Owner:** P2 · **Lab demo:** `solves/s35_pohlig_hellman.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [RSA: smooth p−1 (Pollard p−1)](../rsa-pollard-p-minus-1/README.md) · [Diffie-Hellman with unchecked public keys](../diffie-hellman-invalid-key/README.md) · [Elliptic curves: singular curves](../elliptic-curve-singular/README.md)
> **Practice first:** exercise C35 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Solving g^x = h mod p is hard only when the group order has a large prime factor. If p−1 is smooth, Pohlig-Hellman solves the log modulo each small factor and combines them with CRT.
- **Objective:** Find x and derive the key.
- **Concepts:** Group order, subgroup projection, baby-step giant-step, CRT.
- **Typical difficulty:** Intermediate (one Sage/sympy call; Advanced to implement).

## Recognition

- p, g, h given and x needed.
- Factoring p−1 shows only small primes (≤ 2^40).

## Prerequisites

- For each prime power qᵉ | p−1: x mod qᵉ from (g^((p−1)/qᵉ), h^((p−1)/qᵉ)).
- BSGS solves each piece in √q steps.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| SageMath | Number theory, curves, discrete logs, lattices | `discrete_log(Mod(h, p), Mod(g, p))` |
| sympy `discrete_log` | Uses Pohlig-Hellman automatically for smooth orders | `discrete_log(p, h, g)` |
| sympy `factorint` | Check smoothness of p−1 | `factorint(p-1)` |
| openssl enc | Decrypt AES/DES with a recovered key from the terminal | `openssl enc -d -aes-256-cbc -K <hex> -iv <hex> -in ct.bin` |

### Scripts and automation

- Lab helper `solves/common.py`: `try_key(key, iv_ct)` decrypts IV‖AES-CBC and returns the flag or `None` (a wrong key almost always fails the padding check)

## Solving workflow

1. Factor p−1. Largest factor ≤ ~2^40 → feasible.
2. Run Pohlig-Hellman (Sage/sympy) or implement: project, BSGS, CRT.
3. Verify pow(g, x, p) == h.
4. Derive the key.

**If that fails:**
- Large prime factor but x is small → BSGS / Pollard kangaroo on x directly.
- Elliptic curves: same idea with the curve order (`E.order().factor()`).

## Worked example (verified in the local lab)

`dlp.json`: p with p−1 made of primes below 2^20, generator g, h = g^x; the flag is encrypted with SHA-256(str(x)).

Challenge files (`public/35/`): `README.txt`, `dlp.json`

<!-- BEGIN demo-code s35 -->
_File: `challenges/cryptography/scripts/lab/solves/s35_pohlig_hellman.py`_

```python
"""35 Discrete log in a group with smooth order: p-1 factors into primes < 2^20, so Pohlig-Hellman
solves x mod each small factor and combines them with CRT."""
import hashlib
import json
from sympy import factorint
from sympy.ntheory import discrete_log
from common import pub, step, show, done, try_key

d = json.loads(pub("35", "dlp.json"))
p, g, h = d["p"], d["g"], d["h"]
f = factorint(p - 1)
show("p - 1 factors", f"{len(f)} primes, largest {max(f).bit_length()} bits")
step("sympy.discrete_log uses Pohlig-Hellman for smooth orders (Sage: discrete_log(Mod(h,p), Mod(g,p)))")
x = discrete_log(p, h, g)
show("x", x)
done(try_key(hashlib.sha256(str(x).encode()).digest(), bytes.fromhex(d["flag_enc"])))
```
<!-- END demo-code s35 -->

Output of the verified run:

<!-- BEGIN demo-output s35 -->
```text
$ python3 solves/s35_pohlig_hellman.py
p - 1 factors: 14 primes, largest 20 bits
[*] sympy.discrete_log uses Pohlig-Hellman for smooth orders (Sage: discrete_log(Mod(h,p), Mod(g,p)))
    x: 8277026257227070461447891844372861992980325022943260010563676957603639607122
[+] FLAG: FLAG{pohlig_hellman_splits_the_group}
```
<!-- END demo-output s35 -->

**Why it works:** each prime factor is at most a million, so each sub-log takes ~1,000 BSGS steps; CRT rebuilds the full x.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s35 -->
_File: `challenges/cryptography/scripts/lab/solves/s35_pohlig_hellman.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 35 Discrete log in a smooth-order group: factor p-1, then sympy's discrete_log (Pohlig-Hellman inside).
# In Sage: discrete_log(Mod(h, p), Mod(g, p)). Then openssl decrypts with key = SHA-256(str(x)).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
J=../public/35/dlp.json
x=$(python3 - $(jq -r '.p, .g, .h' $J) <<'PY'
import sys
from sympy import factorint
from sympy.ntheory import discrete_log
p, g, h = map(int, sys.argv[1:])
f = factorint(p - 1)
print(f"    p-1 = {' * '.join(f'{q}^{e}' if e > 1 else str(q) for q, e in sorted(f.items()))}", file=sys.stderr)
print(discrete_log(p, h, g))
PY
)
echo "    x = $x"
F=$(jq -r .flag_enc $J); key=$(printf %s "$x" | sha256sum | cut -d' ' -f1)
printf %s "${F:32}" | xxd -r -p | openssl enc -d -aes-256-cbc -K "$key" -iv "${F:0:32}" | tee /tmp/pt.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
```
<!-- END demo-kali s35 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s35 -->
```text
$ bash solves/s35_pohlig_hellman.sh
p-1 = 2 * 527081 * 571037 * 572051 * 625111 * 628679 * 687779 * 904069 * 926567 * 945481 * 948593 * 976103 * 1011359 * 1043521
    x = 8277026257227070461447891844372861992980325022943260010563676957603639607122
FLAG{pohlig_hellman_splits_the_group}
[+] FLAG: FLAG{pohlig_hellman_splits_the_group}
```
<!-- END demo-kali-output s35 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- The log is only unique modulo the order of g: if g is not a generator and the key is derived from x itself, also try x + k·ord(g).
- Hashing x as bytes instead of its decimal string.

### Advanced techniques and variations

- Index calculus for medium prime fields.
- Same smoothness flaw in ECC with unchecked curve orders.

## Quick reference

| Clue / situation | First action |
|---|---|
| p−1 smooth | `discrete_log` (Pohlig-Hellman) |
| x small | BSGS / kangaroo |
