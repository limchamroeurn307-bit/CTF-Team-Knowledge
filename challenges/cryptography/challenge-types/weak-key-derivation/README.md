# Weak key derivation (PIN- and password-derived keys)

> **Category:** Cryptography · Symmetric · **Difficulty:** Beginner · **Owner:** P2 · **Lab demo:** `solves/s16_pin_key.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Password hashes: wordlists and rules](../password-cracking-rules/README.md) · [PBKDF2 and slow hashes with weak parameters](../slow-hash-weak-parameters/README.md) · [Predictable PRNG seeds (time-based)](../weak-prng-seed/README.md)
> **Practice first:** exercise C16 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** AES itself is fine, but the key is computed from something small: a 4-digit PIN, a short password, a date. The key space is the input space, not 2^128.
- **Objective:** Enumerate every possible input, derive the key the same way, and recognise the right one.
- **Concepts:** Key space vs. key length, key derivation functions (KDF), padding as a correctness check.
- **Typical difficulty:** Beginner when the derivation is given; Intermediate when you have to find it in code.

## Recognition

- Source shows `key = sha256(pin)`, `md5(password)`, `key = str(birthday).ljust(16)`.
- README mentions a PIN, a passphrase, a date or a username used as the key.
- Ciphertext is `IV ‖ CT` (length a multiple of 16 plus 16) and nothing else is weak.

## Prerequisites

- AES-CBC with PKCS#7: a wrong key gives random-looking bytes whose last byte is almost never valid padding.
- Hashing a string vs. its bytes (`'0042'` vs. `42`): reproduce the exact encoding.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Python + hashlib | Loop over the input space, derive, try | `hashlib.sha256(f'{pin:04d}'.encode()).digest()` |
| openssl enc | Decrypt AES/DES with a recovered key from the terminal | `openssl enc -d -aes-256-cbc -K <hex> -iv <hex> -in ct.bin` |
| hashcat | If the derivation is a plain hash and you also have a hash of the secret | `hashcat -m 1400 -a 3 hash.txt ?d?d?d?d` |

### Scripts and automation

- Lab helper `solves/common.py`: `try_key(key, iv_ct)` decrypts IV‖AES-CBC and returns the flag or `None` (a wrong key almost always fails the padding check)

## Solving workflow

1. Find exactly how the key is derived (hash, encoding, truncation, padding of the input).
2. Size the input space: 10^4 PINs, 36^6 passwords, 365 dates… anything below ~2^32 is brute-forceable.
3. For each candidate: derive the key, decrypt, keep it only if the padding is valid **and** the plaintext looks right (`FLAG{`, printable).
4. Decrypt the whole file with the winning key.

**If that fails:**
- Space too large for a loop → see if part of the input is known (prefix, length, character set) and shrink it.
- Derivation uses a slow KDF → [PBKDF2 / slow hashes](../slow-hash-weak-parameters/README.md): use hashcat.

## Worked example (verified in the local lab)

`flag.enc` is IV‖AES-256-CBC; the README says the key is SHA-256 of a 4-digit PIN.

Challenge files (`public/16/`): `README.txt`, `flag.enc`

<!-- BEGIN demo-code s16 -->
_File: `challenges/cryptography/scripts/lab/solves/s16_pin_key.py`_

```python
"""16 Weak key derivation: key = SHA-256(4-digit PIN) -> only 10,000 keys. Try them all."""
import hashlib
from common import pub, step, show, done, try_key

ct = bytes.fromhex(pub("16", "flag.enc").strip())
show("file", f"{len(ct)} bytes = 16 IV + {len(ct) - 16} ciphertext")
step("For each PIN 0000-9999: key = SHA-256(pin); a wrong key almost always fails the PKCS#7 padding check")
for pin in range(10000):
    flag = try_key(hashlib.sha256(f"{pin:04d}".encode()).digest(), ct)
    if flag:
        show("PIN", f"{pin:04d}")
        break
done(flag)
```
<!-- END demo-code s16 -->

Output of the verified run:

<!-- BEGIN demo-output s16 -->
```text
$ python3 solves/s16_pin_key.py
file: 64 bytes = 16 IV + 48 ciphertext
[*] For each PIN 0000-9999: key = SHA-256(pin); a wrong key almost always fails the PKCS#7 padding check
    PIN: 4224
[+] FLAG: FLAG{four_digit_pin_is_not_a_key}
```
<!-- END demo-output s16 -->

**Why it works:** 10,000 candidates take under a second in Python. Valid padding filters out nearly every wrong key; the `FLAG{` check removes the rare false positive.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s16 -->
_File: `challenges/cryptography/scripts/lab/solves/s16_pin_key.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 16 Weak key derivation on Kali: key = SHA-256(PIN), so loop over all 10,000 PINs with sha256sum + openssl.
# openssl exits non-zero on bad PKCS#7 padding, which rejects almost every wrong key; grep confirms the rest.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
F=$(cat ../public/16/flag.enc); IV=${F:0:32}; CT=${F:32}
printf %s "$CT" | xxd -r -p > /tmp/c16.bin
for pin in $(seq -w 0000 9999); do
  key=$(printf %s "$pin" | sha256sum | cut -d' ' -f1)
  if out=$(openssl enc -d -aes-256-cbc -K "$key" -iv "$IV" -in /tmp/c16.bin 2>/dev/null) && [[ $out == *FLAG{* ]]; then
    echo "    PIN $pin -> $out"; break
  fi
done
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' <<< "$out" | head -1)"
```
<!-- END demo-kali s16 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s16 -->
```text
$ bash solves/s16_pin_key.sh
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
s16_pin_key.sh: line 10: warning: command substitution: ignored null byte in input
    PIN 4224 -> FLAG{four_digit_pin_is_not_a_key}
[+] FLAG: FLAG{four_digit_pin_is_not_a_key}
```
<!-- END demo-kali-output s16 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Hashing the integer `42` instead of the string `0042`.
- Accepting the first key with valid padding (1 in 256 wrong keys pass by chance).
- Using AES-128 when the 32-byte SHA-256 key means AES-256.

### Advanced techniques and variations

- Same idea with timestamps, UUIDv1, incrementing IDs or `rand()` seeds: [Predictable PRNG seeds](../weak-prng-seed/README.md).
- Key derived from a username/email: build the candidate list from the challenge's own data.
- Bash loop is fine for 10^4 candidates; beyond ~10^6 write it in Python or C, or use hashcat.

## Quick reference

| Clue / situation | First action |
|---|---|
| `key = hash(small thing)` | Enumerate the small thing |
| Wrong key, valid padding | Also check for `FLAG{` / printable text |
