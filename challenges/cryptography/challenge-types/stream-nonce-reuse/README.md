# Stream cipher key/nonce reuse (CTR, ChaCha20)

> **Category:** Cryptography · Symmetric · **Difficulty:** Beginner → Intermediate · **Owner:** P2 · **Lab demo:** `solves/s19_nonce_reuse.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Many-time pad (keystream reuse across many messages)](../many-time-pad/README.md) · [Known-plaintext attack (XOR with file headers)](../known-plaintext-attack/README.md) · [Single-byte XOR](../single-byte-xor/README.md)
> **Practice first:** exercise C19 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** CTR mode and ChaCha20 turn key+nonce into a keystream XORed with the data. The same key+nonce twice gives the same keystream, so C1 ⊕ C2 = P1 ⊕ P2.
- **Objective:** Use one known plaintext to recover the keystream and decrypt the other message.
- **Concepts:** XOR algebra, keystream, known plaintext.
- **Typical difficulty:** Beginner with a known plaintext; Intermediate without (see many-time pad).

## Recognition

- Two or more ciphertexts and a fixed or missing nonce in the code (`nonce = b'\x00'*8`).
- One of the plaintexts is public or guessable (a report, JSON, file header).
- Ciphertext length equals plaintext length (no padding).

## Prerequisites

- `a ⊕ b ⊕ b = a`.
- CTR/ChaCha20 are stream ciphers: no padding, byte-for-byte.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| xortool-xor | XOR several files together from the shell | `xortool-xor -f a.enc -f b.enc -f a.txt -n` |
| Python | XOR byte strings | `bytes(x ^ y for x, y in zip(a, b))` |
| CyberChef | XOR with a hex key, quick checks | *XOR* with key from file |

### Scripts and automation

- `challenges/cryptography/scripts/xor_breaker.py` when only statistics are available
- [Many-time pad](../many-time-pad/README.md) for many messages and no known plaintext

## Solving workflow

1. Confirm the reuse (same nonce in code/metadata, or equal-length outputs from one session).
2. keystream = known_plaintext ⊕ its ciphertext.
3. flag = flag_ciphertext ⊕ keystream (only as far as the keystream reaches).
4. If the keystream is shorter than the flag, guess more plaintext (crib-drag) to extend it.

**If that fails:**
- No known plaintext → [many-time pad](../many-time-pad/README.md) statistics or crib dragging.
- GCM with a reused nonce also leaks the authentication key (forbidden attack); advanced.

## Worked example (verified in the local lab)

`report.json` and its encryption `report.json.enc` are both public; `flag.txt.enc` was encrypted with the same key and nonce.

Challenge files (`public/19/`): `README.txt`, `flag.txt.enc`, `report.json`, `report.json.enc`

<!-- BEGIN demo-code s19 -->
_File: `challenges/cryptography/scripts/lab/solves/s19_nonce_reuse.py`_

```python
"""19 Stream-cipher key/nonce reuse: same key + nonce = same keystream, so
flag = flag_ct XOR report_ct XOR report (the published plaintext)."""
from common import pub, step, show, done, find_flag

rep, rep_ct, flag_ct = pub("19", "report.json", "rb"), pub("19", "report.json.enc", "rb"), pub("19", "flag.txt.enc", "rb")
step("keystream = report XOR report.enc (known plaintext)")
ks = bytes(a ^ b for a, b in zip(rep, rep_ct))
show("keystream bytes", len(ks))
pt = bytes(a ^ b for a, b in zip(flag_ct, ks))
show("flag.txt", pt)
done(find_flag(pt))
```
<!-- END demo-code s19 -->

Output of the verified run:

<!-- BEGIN demo-output s19 -->
```text
$ python3 solves/s19_nonce_reuse.py
[*] keystream = report XOR report.enc (known plaintext)
    keystream bytes: 139
    flag.txt: b'FLAG{same_key_same_nonce_same_stream}'
[+] FLAG: FLAG{same_key_same_nonce_same_stream}
```
<!-- END demo-output s19 -->

**Why it works:** both files used the same keystream, so XORing out the known report gives the keystream, which then decrypts the flag.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s19 -->
_File: `challenges/cryptography/scripts/lab/solves/s19_nonce_reuse.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 19 Keystream reuse on Kali: flag.enc XOR report.enc XOR report = flag. xortool-xor XORs several files at once
# (it repeats the shorter inputs, so cut everything to the flag's length first).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
cd ../public/19
n=$(stat -c %s flag.txt.enc)
head -c $n report.json > /tmp/r19; head -c $n report.json.enc > /tmp/re19
xortool-xor -f flag.txt.enc -f /tmp/re19 -f /tmp/r19 -n | tee /tmp/c19.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/c19.txt | head -1)"
```
<!-- END demo-kali s19 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s19 -->
```text
$ bash solves/s19_nonce_reuse.sh
FLAG{same_key_same_nonce_same_stream}
[+] FLAG: FLAG{same_key_same_nonce_same_stream}
```
<!-- END demo-kali-output s19 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- XORing files of different lengths with a tool that repeats the shorter one (cut to length first).
- Assuming the nonce is part of the ciphertext and stripping bytes.

### Advanced techniques and variations

- Reused nonce in AES-GCM: also recovers GHASH key H and allows forgeries.
- Reused keystream across two images: XOR shows the outlines of both (visual many-time pad).

## Quick reference

| Clue / situation | First action |
|---|---|
| Same nonce + one known plaintext | keystream = P ⊕ C |
| Same nonce, nothing known | Many-time pad |
