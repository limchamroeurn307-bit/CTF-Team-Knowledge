# Diffie-Hellman with unchecked public keys

> **Category:** Cryptography · Public key · **Difficulty:** Intermediate · **Owner:** P2 · **Lab demo:** `solves/s21_dh_invalid_key.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Discrete log in smooth groups (Pohlig-Hellman)](../discrete-log-pohlig-hellman/README.md) · [Elliptic curves: singular curves](../elliptic-curve-singular/README.md)
> **Practice first:** exercise C21 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** If a DH server accepts any public value A, an attacker can send an element of tiny order (1, p−1, or a small-subgroup element), forcing the shared secret into a handful of values.
- **Objective:** Choose A so the shared secret s = A^b mod p is predictable, then derive the key.
- **Concepts:** Group order, subgroups, Lagrange: the order of an element divides p−1.
- **Typical difficulty:** Intermediate.

## Recognition

- Server prints p, g, its public B, and asks for your A.
- Server rejects 0 and 1 but nothing else.
- Shared secret is hashed into an AES key that encrypts the flag.

## Prerequisites

- (p−1)² = 1 mod p, so p−1 has order 2: (p−1)^b is 1 or p−1.
- Small subgroups exist when p−1 has small factors.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| ncat + bash coproc | Talk to a line-based oracle straight from the shell | `coproc NC { ncat host port; }` (see the Kali solution) |
| pwntools | Scripted talk to `nc` oracle services | `r = remote(host, port); r.sendline(...); r.recvline()` |
| bc | Big-number arithmetic in the shell (`p - 1`) | `echo "$p - 1" \| BC_LINE_LENGTH=0 bc` |
| openssl enc | Decrypt AES/DES with a recovered key from the terminal | `openssl enc -d -aes-256-cbc -K <hex> -iv <hex> -in ct.bin` |

### Scripts and automation

- Lab helper `solves/common.py`: `try_key(key, iv_ct)` decrypts IV‖AES-CBC and returns the flag or `None` (a wrong key almost always fails the padding check)

## Solving workflow

1. Read p, g, B from the banner and note which A values are rejected.
2. Send A = p−1 (order 2). If refused, factor p−1 and send an element of another small order.
3. Enumerate the possible secrets (1 and p−1 for order 2) and try each derived key.
4. Keep the key that decrypts to a flag.

**If that fails:**
- Server checks 1 < A < p−1: use a small-subgroup element h = g'^((p−1)/r) for small prime r and try r secrets; repeat for several r and CRT to recover b.
- Safe prime (p = 2q+1) with checks: look for another bug.

## Worked example (verified in the local lab)

Service on port 6021 prints p, g, B and waits for `A <int>`; it answers with the flag encrypted under SHA-256(str(shared secret)).

Challenge files (`public/21/`): `README.txt`

<!-- BEGIN demo-code s21 -->
_File: `challenges/cryptography/scripts/lab/solves/s21_dh_invalid_key.py`_

```python
"""21 Diffie-Hellman with unchecked public keys: A = p-1 has order 2, so the shared secret
s = (p-1)^b is 1 or p-1 whatever the server's secret b is."""
import hashlib
from common import Remote, step, show, done, try_key

r = Remote(6021)
p = int(r.recvline().split("=")[1]); r.recvline(); r.recvline(); r.recvline()
step("0 and 1 are rejected, but p-1 (= -1 mod p) is not")
ct = bytes.fromhex(r.ask(f"A {p - 1}"))
flag = None
for s in (1, p - 1):
    flag = try_key(hashlib.sha256(str(s).encode()).digest(), ct)
    if flag:
        show("shared secret", "1" if s == 1 else "p-1")
        break
done(flag)
```
<!-- END demo-code s21 -->

Output of the verified run:

<!-- BEGIN demo-output s21 -->
```text
$ python3 solves/s21_dh_invalid_key.py
[*] 0 and 1 are rejected, but p-1 (= -1 mod p) is not
    shared secret: p-1
[+] FLAG: FLAG{public_key_of_one_is_not_a_key}
```
<!-- END demo-output s21 -->

**Why it works:** whatever the server's secret b is, (p−1)^b is 1 (b even) or p−1 (b odd), so only two keys need trying.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s21 -->
_File: `challenges/cryptography/scripts/lab/solves/s21_dh_invalid_key.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 21 Diffie-Hellman invalid public key from a Kali terminal: send A = p-1, then the shared secret is 1 or p-1;
# try both keys SHA-256(str(s)) with openssl.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
coproc NC { ncat 127.0.0.1 6021; }
exec {IN}<&"${NC[0]}" {OUT}>&"${NC[1]}"
read -t 5 -r L1 <&$IN; for i in 1 2 3; do read -t 5 -r _ <&$IN; done
p=${L1#p = }
pm1=$(echo "$p - 1" | BC_LINE_LENGTH=0 bc)
echo "A $pm1" >&$OUT; read -t 5 -r CT <&$IN
for s in 1 "$pm1"; do
  key=$(printf %s "$s" | sha256sum | cut -d' ' -f1)
  if out=$(printf %s "${CT:32}" | xxd -r -p | openssl enc -d -aes-256-cbc -K "$key" -iv "${CT:0:32}" 2>/dev/null); then
    echo "    shared secret ${s:0:12}... -> $out"; break
  fi
done
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' <<< "$out" | head -1)"
```
<!-- END demo-kali s21 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s21 -->
```text
$ bash solves/s21_dh_invalid_key.sh
shared secret 119788069727... -> FLAG{public_key_of_one_is_not_a_key}
[+] FLAG: FLAG{public_key_of_one_is_not_a_key}
```
<!-- END demo-kali-output s21 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Hashing the secret as bytes when the server hashes its decimal string.
- Sending A in hex when the server expects decimal.

### Advanced techniques and variations

- Small-subgroup confinement on many subgroups + CRT recovers the server's private key (Lim–Lee attack).
- Invalid-curve attacks are the ECC version: send points on a weaker curve.

## Quick reference

| Clue / situation | First action |
|---|---|
| DH server, only 0/1 rejected | Send A = p − 1 |
| p − 1 smooth | Small-subgroup attack + CRT |
