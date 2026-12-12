# ECDSA nonce reuse

> **Category:** Cryptography · Public key · **Difficulty:** Intermediate · **Owner:** P2 · **Lab demo:** `solves/s25_ecdsa_nonce_reuse.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Elliptic curves: singular curves](../elliptic-curve-singular/README.md) · [Predictable PRNG seeds (time-based)](../weak-prng-seed/README.md)
> **Practice first:** exercise C25 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** An ECDSA signature uses a secret nonce k. Two signatures with the same k (visible as the same r) give two equations that reveal k and then the private key d.
- **Objective:** Recover d from two signatures that share r.
- **Concepts:** s = k⁻¹(z + r·d) mod n; solving two linear equations mod n.
- **Typical difficulty:** Intermediate.

## Recognition

- Several (r, s) signatures with a repeated r.
- Code with a fixed or poorly random k (`k = 12345`, `k = time()`).
- Bitcoin/PlayStation 3 style stories.

## Prerequisites

- z = hash of the message as an integer (same hash and truncation as the signer).
- n = order of the curve group (secp256k1, P-256…).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Python | Two modular formulas | `k = (z1-z2)/(s1-s2)`, `d = (s1*k - z1)/r` mod n |
| jq | Spot repeated r values in JSON | `jq -r '.signatures[].r' f.json \| sort \| uniq -c` |
| SageMath | Number theory, curves, discrete logs, lattices | `discrete_log(Mod(h, p), Mod(g, p))` |
| openssl enc | Decrypt AES/DES with a recovered key from the terminal | `openssl enc -d -aes-256-cbc -K <hex> -iv <hex> -in ct.bin` |

### Scripts and automation

- Lab helper `solves/common.py`: `try_key(key, iv_ct)` decrypts IV‖AES-CBC and returns the flag or `None` (a wrong key almost always fails the padding check)

## Solving workflow

1. Find two signatures with equal r.
2. Compute z1, z2 exactly as the signer did.
3. k = (z1 − z2)·(s1 − s2)⁻¹ mod n.
4. d = (s1·k − z1)·r⁻¹ mod n; verify by checking d·G = public key if it is given.
5. Use d as instructed.

**If that fails:**
- Nonces not equal but related (k2 = k1 + 1, LCG) → still linear: solve the system.
- A few known nonce bits per signature → lattice (hidden number problem) attack in Sage.

## Worked example (verified in the local lab)

`signatures.json` holds two messages signed on secp256k1 with the same nonce, and the flag encrypted with key SHA-256(str(d)).

Challenge files (`public/25/`): `README.txt`, `signatures.json`

<!-- BEGIN demo-code s25 -->
_File: `challenges/cryptography/scripts/lab/solves/s25_ecdsa_nonce_reuse.py`_

```python
"""25 ECDSA nonce reuse: equal r values mean the same k. From two signatures:
k = (z1 - z2) / (s1 - s2),  d = (s1*k - z1) / r   (mod n)."""
import hashlib
import json
from common import pub, step, show, done, try_key

N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141     # secp256k1 group order
c = json.loads(pub("25", "signatures.json"))
(s1, s2) = c["signatures"]
show("r values equal", s1["r"] == s2["r"])
z = lambda m: int.from_bytes(hashlib.sha256(m.encode()).digest(), "big")
z1, z2 = z(s1["msg"]), z(s2["msg"])
k = (z1 - z2) * pow(s1["s"] - s2["s"], -1, N) % N
d = (s1["s"] * k - z1) * pow(s1["r"], -1, N) % N
show("private key d", hex(d))
done(try_key(hashlib.sha256(str(d).encode()).digest(), bytes.fromhex(c["flag_enc"])))
```
<!-- END demo-code s25 -->

Output of the verified run:

<!-- BEGIN demo-output s25 -->
```text
$ python3 solves/s25_ecdsa_nonce_reuse.py
r values equal: True
    private key d: 0xb32f159d5e0cb7aefdc3c343e6865af94b1e068e304f8421f9362e2f00ea95bb
[+] FLAG: FLAG{reused_k_leaks_the_private_key}
```
<!-- END demo-output s25 -->

**Why it works:** with equal r, subtracting the two signature equations cancels d and leaves k; one equation then gives d.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s25 -->
_File: `challenges/cryptography/scripts/lab/solves/s25_ecdsa_nonce_reuse.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 25 ECDSA nonce reuse: jq shows the repeated r, python3 does the two modular formulas, openssl decrypts.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
J=../public/25/signatures.json
echo "    r values: $(jq -r '.signatures[].r' $J | cut -c1-20 | sort | uniq -c | tr -s ' ' | tr '\n' ';')"
d=$(python3 - $J <<'PY'
import hashlib, json, sys
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141     # secp256k1 order
s1, s2 = json.load(open(sys.argv[1]))["signatures"]
z = lambda m: int.from_bytes(hashlib.sha256(m.encode()).digest(), "big")
k = (z(s1["msg"]) - z(s2["msg"])) * pow(s1["s"] - s2["s"], -1, N) % N     # same k in both
print((s1["s"] * k - z(s1["msg"])) * pow(s1["r"], -1, N) % N)             # private key
PY
)
echo "    d = $d"
dec() { printf %s "${2:32}" | xxd -r -p | openssl enc -d -aes-256-cbc -K "$1" -iv "${2:0:32}"; }   # key hex, IV||CT hex
dec "$(printf %s "$d" | sha256sum | cut -d' ' -f1)" "$(jq -r .flag_enc $J)" | tee /tmp/c25.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/c25.txt | head -1)"
```
<!-- END demo-kali s25 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s25 -->
```text
$ bash solves/s25_ecdsa_nonce_reuse.sh
r values:  2 11429946983874503900;
    d = 81047190887738764025421856365634358796463962613534388562989028496160504583611
FLAG{reused_k_leaks_the_private_key}
[+] FLAG: FLAG{reused_k_leaks_the_private_key}
```
<!-- END demo-kali-output s25 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Using the wrong n (field prime p instead of group order n).
- Hashing the message differently (hex string vs. bytes).

### Advanced techniques and variations

- Biased nonces (top bits zero): lattice attack with ~50–100 signatures.
- EdDSA is deterministic and avoids this, unless implemented wrongly.

## Quick reference

| Clue / situation | First action |
|---|---|
| Repeated r | Solve for k, then d |
| Biased k | Hidden number problem (lattice) |
