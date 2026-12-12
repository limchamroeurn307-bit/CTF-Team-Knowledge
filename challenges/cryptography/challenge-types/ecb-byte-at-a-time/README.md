# ECB byte-at-a-time (chosen-plaintext)

> **Category:** Cryptography · Oracles & side channels · **Difficulty:** Intermediate · **Owner:** P2 · **Lab demo:** `solves/s44_ecb_byte_at_a_time.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [AES-ECB block cut-and-paste](../ecb-cut-and-paste/README.md) · [CBC padding oracle](../cbc-padding-oracle/README.md)
> **Practice first:** exercise C44 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** An oracle that returns ECB(your_input ‖ secret) leaks the secret one byte at a time: line up one unknown byte at the end of a block and match it against 256 candidate blocks.
- **Objective:** Recover the appended secret.
- **Concepts:** Block alignment, chosen-plaintext attacks, dictionary of blocks.
- **Typical difficulty:** Intermediate.

## Recognition

- 'Encrypt' endpoint whose output grows with your input and contains a hidden suffix.
- Repeated blocks for repeated input (ECB).
- Cryptopals set 2 style.

## Prerequisites

- Block size from the length jump as input grows.
- With (bs − 1 − k) filler bytes, the block holding byte k of the secret is fully known except its last byte.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| pwntools | Scripted talk to `nc` oracle services | `r = remote(host, port); r.sendline(...); r.recvline()` |
| Python | Dictionary of 256 encrypted blocks per byte | see the worked example |

### Scripts and automation

- `solves/common.py` `Remote(port)` (lab helper)

## Solving workflow

1. Find the block size and confirm ECB.
2. For byte k: send `A` × (bs − 1 − k mod bs), note the target block.
3. Try all 256 values for the last byte of (known filler + known secret + guess); match the target block.
4. Repeat until padding or `}`.

**If that fails:**
- Random-length prefix added by the server → first find a filler that aligns your input (two identical blocks appear).
- CBC with fixed IV: the first block behaves like ECB for the same trick.

## Worked example (verified in the local lab)

Service on port 6044: `encrypt <hex>` returns AES-128-ECB(input ‖ flag).

Challenge files (`public/44/`): `README.txt`

<!-- BEGIN demo-code s44 -->
_File: `challenges/cryptography/scripts/lab/solves/s44_ecb_byte_at_a_time.py`_

```python
"""44 ECB byte-at-a-time: the server encrypts input || secret. Shift the secret so one unknown byte
sits at the end of a block of our known bytes, then match it against a dictionary of 256 blocks."""
from common import Remote, step, show, done, find_flag

r = Remote(6044)
r.recvline()
enc = lambda b: bytes.fromhex(r.ask("encrypt " + b.hex()))
base = len(enc(b""))
step("Block size: input length at which the ciphertext grows")
for i in range(1, 33):
    if len(enc(b"A" * i)) > base:
        bs = len(enc(b"A" * i)) - base
        break
show("block size", bs)
show("ECB check (identical blocks repeat)", enc(b"A" * 32)[:16] == enc(b"A" * 32)[16:32])
secret = b""
while True:
    pad = b"A" * (bs - 1 - len(secret) % bs)
    blk = len(secret) // bs
    target = enc(pad)[blk * bs:(blk + 1) * bs]
    prefix = (pad + secret)[-(bs - 1):]
    found = next((bytes([c]) for c in range(256) if enc(prefix + bytes([c]))[:bs] == target), None)
    if found is None or found == b"\x01":            # reached the padding
        break
    secret += found
    if secret.endswith(b"}"):
        break
show("secret", secret)
done(find_flag(secret))
```
<!-- END demo-code s44 -->

Output of the verified run:

<!-- BEGIN demo-output s44 -->
```text
$ python3 solves/s44_ecb_byte_at_a_time.py
[*] Block size: input length at which the ciphertext grows
    block size: 16
    ECB check (identical blocks repeat): True
    secret: b'FLAG{byte_at_a_time_ecb}'
[+] FLAG: FLAG{byte_at_a_time_ecb}
```
<!-- END demo-output s44 -->

**Why it works:** each query exposes exactly one unknown byte at the end of a block; 256 guesses identify it, so the secret falls in ~256 × length queries.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s44 -->
_File: `challenges/cryptography/scripts/lab/solves/s44_ecb_byte_at_a_time.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 44 ECB byte-at-a-time with pwntools: line up one unknown byte at the end of a block, then match it
# against the 256 possible blocks.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
python3 - <<'PY' | tee /tmp/pt.txt
from pwn import remote, context
context.log_level = "error"
r = remote("127.0.0.1", 6044); r.recvline()
enc = lambda b: (r.sendline(b"encrypt " + b.hex().encode()), bytes.fromhex(r.recvline().decode()))[1]
base = len(enc(b""))
bs = next(len(enc(b"A" * i)) - base for i in range(1, 33) if len(enc(b"A" * i)) > base)
print(f"    block size {bs}, repeated blocks for 32 x A: {enc(b'A' * 32)[:16] == enc(b'A' * 32)[16:32]}")
s = b""
while not s.endswith(b"}"):
    p = b"A" * (bs - 1 - len(s) % bs); k = len(s) // bs
    target = enc(p)[k * bs:(k + 1) * bs]
    pre = (p + s)[-(bs - 1):]
    s += next(bytes([c]) for c in range(256) if enc(pre + bytes([c]))[:bs] == target)
print(s.decode())
PY
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
```
<!-- END demo-kali s44 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s44 -->
```text
$ bash solves/s44_ecb_byte_at_a_time.sh
block size 16, repeated blocks for 32 x A: True
FLAG{byte_at_a_time_ecb}
[+] FLAG: FLAG{byte_at_a_time_ecb}
```
<!-- END demo-kali-output s44 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Comparing the wrong block index once the secret passes 16 bytes.
- Stopping at the first byte that matches PKCS#7 padding (`0x01`) and treating it as data.

### Advanced techniques and variations

- Harder variant with random prefix (Cryptopals 14).
- The same leak with compression (CRIME/BREACH): length instead of blocks.

## Quick reference

| Clue / situation | First action |
|---|---|
| Encrypt(input ‖ secret), ECB | Byte-at-a-time |
| Random prefix | Align with a known filler first |
