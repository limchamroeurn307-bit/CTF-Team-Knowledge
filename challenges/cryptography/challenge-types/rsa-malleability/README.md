# Textbook RSA malleability (decryption oracle)

> **Category:** Cryptography · Public key · **Difficulty:** Intermediate · **Owner:** P2 · **Lab demo:** `solves/s27_rsa_malleability.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [RSA basics and small moduli](../rsa-small-modulus/README.md) · [CBC padding oracle](../cbc-padding-oracle/README.md)
> **Practice first:** exercise C27 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Textbook RSA is multiplicative: Enc(a)·Enc(b) = Enc(a·b). A decryption oracle that refuses only the exact flag ciphertext will happily decrypt a disguised version.
- **Objective:** Blind the ciphertext, have it decrypted, and unblind the result.
- **Concepts:** Homomorphic property, blinding factor, modular inverse.
- **Typical difficulty:** Intermediate.

## Recognition

- Service that decrypts any ciphertext except c.
- No padding (OAEP) in the code.
- 'Decryption oracle', 'we never decrypt the flag'.

## Prerequisites

- (c·r^e)^d = m·r mod n.
- Divide by r: multiply by r⁻¹ mod n.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| ncat + bash coproc | Talk to a line-based oracle straight from the shell | `coproc NC { ncat host port; }` (see the Kali solution) |
| pwntools | Scripted talk to `nc` oracle services | `r = remote(host, port); r.sendline(...); r.recvline()` |
| bc / python3 -c | Big-integer arithmetic from the shell | `python3 -c 'print(c*pow(2,e,n)%n)'` |

### Scripts and automation

- `solves/common.py` `Remote(port)` (lab helper)

## Solving workflow

1. Read n, e, c.
2. Pick r = 2 (any r coprime to n).
3. Send c' = c·r^e mod n; receive m' = m·r mod n.
4. m = m'·r⁻¹ mod n; convert to bytes.

**If that fails:**
- Oracle only reveals parity (LSB oracle) → binary search on m with repeated doubling.
- PKCS#1 v1.5 padding oracle → Bleichenbacher (many queries).

## Worked example (verified in the local lab)

Service on port 6027 prints n, e, c and answers `decrypt <hex>` for anything but c.

Challenge files (`public/27/`): `README.txt`

<!-- BEGIN demo-code s27 -->
_File: `challenges/cryptography/scripts/lab/solves/s27_rsa_malleability.py`_

```python
"""27 Textbook RSA is malleable: Enc(2)*c decrypts to 2m. The oracle refuses c, but not 2^e*c."""
from Crypto.Util.number import long_to_bytes
from common import Remote, step, show, done, find_flag

r = Remote(6027)
n = int(r.recvline().split("=")[1]); e = int(r.recvline().split("=")[1]); c = int(r.recvline().split("=")[1]); r.recvline()
show("decrypt c", r.ask(f"decrypt {c:x}"))
step("Ask for c' = c * 2^e mod n; the answer is 2m; divide by 2")
m2 = int(r.ask(f"decrypt {c * pow(2, e, n) % n:x}"), 16)
pt = long_to_bytes(m2 * pow(2, -1, n) % n)
show("plaintext", pt)
done(find_flag(pt))
```
<!-- END demo-code s27 -->

Output of the verified run:

<!-- BEGIN demo-output s27 -->
```text
$ python3 solves/s27_rsa_malleability.py
decrypt c: nice try
[*] Ask for c' = c * 2^e mod n; the answer is 2m; divide by 2
    plaintext: b'FLAG{textbook_rsa_is_malleable}'
[+] FLAG: FLAG{textbook_rsa_is_malleable}
```
<!-- END demo-output s27 -->

**Why it works:** the server sees c·2^e, a different number, so it decrypts it to 2m; dividing by 2 mod n gives m.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s27 -->
_File: `challenges/cryptography/scripts/lab/solves/s27_rsa_malleability.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 27 Textbook RSA malleability from a Kali terminal: send c * 2^e mod n (bc does the big numbers),
# the oracle returns 2m, divide by 2 mod n.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
coproc NC { ncat 127.0.0.1 6027; }
exec {IN}<&"${NC[0]}" {OUT}>&"${NC[1]}"
ask() { printf '%s\n' "$1" >&$OUT; read -t 5 -r R <&$IN; echo "$R"; }
read -t 5 -r L <&$IN; n=${L#n = }; read -t 5 -r L <&$IN; e=${L#e = }; read -t 5 -r L <&$IN; c=${L#c = }; read -t 5 -r _ <&$IN
B() { BC_LINE_LENGTH=0 bc <<< "$1"; }
c_hex=$(B "obase=16; $c" | tr A-F a-f)
echo "    decrypt c      -> $(ask "decrypt $c_hex")"
c2=$(python3 -c "print(hex($c * pow(2, $e, $n) % $n)[2:])")
m2=$(ask "decrypt $c2")
echo "    decrypt c*2^e  -> ${m2:0:40}..."
python3 -c "n=$n; m=int('$m2',16)*pow(2,-1,n)%n; print(m.to_bytes((m.bit_length()+7)//8,'big').decode())" | tee /tmp/c27.txt
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/c27.txt | head -1)"
```
<!-- END demo-kali s27 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s27 -->
```text
$ bash solves/s27_rsa_malleability.sh
decrypt c      -> nice try
    decrypt c*2^e  -> 8c98828ef6e8caf0e8c4deded6bee4e6c2bed2e6...
FLAG{textbook_rsa_is_malleable}
[+] FLAG: FLAG{textbook_rsa_is_malleable}
```
<!-- END demo-kali-output s27 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Sending decimal when the server expects hex.
- Dividing by 2 with `//` instead of the modular inverse.

### Advanced techniques and variations

- LSB/parity oracle: log₂(n) queries reveal m.
- Signing oracles: the same property forges signatures on products.

## Quick reference

| Clue / situation | First action |
|---|---|
| Decrypts everything but c | Send c·2^e, divide by 2 |
| Only parity leaks | LSB oracle binary search |
