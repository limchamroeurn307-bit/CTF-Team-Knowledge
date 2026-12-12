# Hash length extension

> **Category:** Cryptography · Hashes · **Difficulty:** Intermediate · **Owner:** P2 · **Lab demo:** `solves/s42_length_extension.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [MACs with short or truncated tags](../truncated-mac/README.md) · [Hash collisions and the birthday bound](../hash-collisions-birthday/README.md)
> **Practice first:** exercise C42 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** MD5, SHA-1 and SHA-256 output their full internal state. A tag H(secret ‖ msg) lets an attacker compute H(secret ‖ msg ‖ padding ‖ extra) without the secret.
- **Objective:** Append data (`;admin=true`) and a valid tag by continuing the hash from the published digest.
- **Concepts:** Merkle–Damgård construction, hash padding, why HMAC exists.
- **Typical difficulty:** Intermediate.

## Recognition

- Tag = `sha256(secret + data)` or `md5(key + msg)` instead of HMAC.
- Server parses the message so appended fields win (`;admin=true`).
- Secret length unknown but bounded.

## Prerequisites

- SHA-256 padding: `0x80`, zeros, 64-bit big-endian bit length; blocks of 64 bytes.
- Digest = state after the last block; you can resume from it.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| hash_extender / HashPump | Standard tools (not installed in this lab) | `hash_extender -d msg -s tag -a ';admin=true' -f sha256 -l 16` |
| Python | Resume SHA-256 from a state (pure-Python compression) | see the worked example |
| pwntools | Scripted talk to `nc` oracle services | `r = remote(host, port); r.sendline(...); r.recvline()` |

### Scripts and automation

- Try every secret length in the stated range: the glue padding depends on it

## Solving workflow

1. Get the message and tag.
2. For each candidate secret length L: glue = padding(L + len(msg)).
3. Resume the hash from the tag, process `extra` with the padding for total length L + len(msg) + len(glue) + len(extra).
4. Send msg ‖ glue ‖ extra with the new tag; stop when the server accepts.

**If that fails:**
- HMAC or SHA-3 → not vulnerable; look elsewhere.
- Truncated SHA-512/256 does not expose the full state.

## Worked example (verified in the local lab)

Service on port 6042 prints a message and SHA-256(secret ‖ message); `verify <hexmsg> <hextag>` gives the flag if the message contains `admin=true`. Secret length is 10–32 bytes.

Challenge files (`public/42/`): `README.txt`

<!-- BEGIN demo-code s42 -->
_File: `challenges/cryptography/scripts/lab/solves/s42_length_extension.py`_

```python
"""42 Length extension: tag = SHA-256(secret || msg). From the tag (the hash state after the padded
input) we can continue hashing: SHA-256(secret || msg || pad || ';admin=true') without the secret.
The secret length is unknown, so try 10-32 bytes."""
import struct
from common import Remote, step, show, done, find_flag

K = [0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5, 0xd807aa98,
     0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174, 0xe49b69c1, 0xefbe4786,
     0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da, 0x983e5152, 0xa831c66d, 0xb00327c8,
     0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967, 0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13,
     0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85, 0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819,
     0xd6990624, 0xf40e3585, 0x106aa070, 0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a,
     0x5b9cca4f, 0x682e6ff3, 0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7,
     0xc67178f2]
rotr = lambda x, n: ((x >> n) | (x << (32 - n))) & 0xFFFFFFFF


def compress(h, block):
    w = list(struct.unpack(">16I", block))
    for i in range(16, 64):
        s0 = rotr(w[i - 15], 7) ^ rotr(w[i - 15], 18) ^ (w[i - 15] >> 3)
        s1 = rotr(w[i - 2], 17) ^ rotr(w[i - 2], 19) ^ (w[i - 2] >> 10)
        w.append((w[i - 16] + s0 + w[i - 7] + s1) & 0xFFFFFFFF)
    a, b, c, d, e, f, g, hh = h
    for i in range(64):
        t1 = (hh + (rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)) + ((e & f) ^ (~e & g)) + K[i] + w[i]) & 0xFFFFFFFF
        t2 = ((rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)) + ((a & b) ^ (a & c) ^ (b & c))) & 0xFFFFFFFF
        a, b, c, d, e, f, g, hh = (t1 + t2) & 0xFFFFFFFF, a, b, c, (d + t1) & 0xFFFFFFFF, e, f, g
    return [(x + y) & 0xFFFFFFFF for x, y in zip(h, (a, b, c, d, e, f, g, hh))]


def padding(length):
    return b"\x80" + b"\x00" * ((55 - length) % 64) + struct.pack(">Q", length * 8)


r = Remote(6042)
msg = bytes.fromhex(r.recvline().split(": ")[1]); tag = r.recvline().split(": ")[1]; r.recvline()
show("message", msg)
ext = b";admin=true"
for slen in range(10, 33):
    glue = padding(slen + len(msg))
    h = list(struct.unpack(">8I", bytes.fromhex(tag)))         # resume from the published state
    total = slen + len(msg) + len(glue) + len(ext)
    data = ext + padding(total)
    for i in range(0, len(data), 64):
        h = compress(h, data[i:i + 64])
    new_tag = b"".join(struct.pack(">I", x) for x in h).hex()
    res = r.ask(f"verify {(msg + glue + ext).hex()} {new_tag}")
    if res.startswith("valid"):
        show("secret length", slen)
        show("server", res)
        break
done(find_flag(res))
```
<!-- END demo-code s42 -->

Output of the verified run:

<!-- BEGIN demo-output s42 -->
```text
$ python3 solves/s42_length_extension.py
message: b'user=guest&expires=2027-01-01'
    secret length: 29
    server: valid. FLAG{sha256_state_continues}
[+] FLAG: FLAG{sha256_state_continues}
```
<!-- END demo-output s42 -->

**Why it works:** the published tag is the hash state after the padded secret‖message, so processing more blocks from that state equals hashing the longer message with the secret.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s42 -->
_File: `challenges/cryptography/scripts/lab/solves/s42_length_extension.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 42 SHA-256 length extension. On Kali the usual tool is hash_extender / hashpump (not installed in this lab),
# so a python3 heredoc resumes SHA-256 from the published tag; pwntools tries secret lengths 10-32.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
python3 - <<'PY' | tee /tmp/pt.txt
import struct
from pwn import remote, context
context.log_level = "error"
K = [int(x, 16) for x in """428a2f98 71374491 b5c0fbcf e9b5dba5 3956c25b 59f111f1 923f82a4 ab1c5ed5 d807aa98 12835b01
 243185be 550c7dc3 72be5d74 80deb1fe 9bdc06a7 c19bf174 e49b69c1 efbe4786 0fc19dc6 240ca1cc 2de92c6f 4a7484aa 5cb0a9dc
 76f988da 983e5152 a831c66d b00327c8 bf597fc7 c6e00bf3 d5a79147 06ca6351 14292967 27b70a85 2e1b2138 4d2c6dfc 53380d13
 650a7354 766a0abb 81c2c92e 92722c85 a2bfe8a1 a81a664b c24b8b70 c76c51a3 d192e819 d6990624 f40e3585 106aa070 19a4c116
 1e376c08 2748774c 34b0bcb5 391c0cb3 4ed8aa4a 5b9cca4f 682e6ff3 748f82ee 78a5636f 84c87814 8cc70208 90befffa a4506ceb
 bef9a3f7 c67178f2""".split()]
R = lambda x, n: (x >> n | x << (32 - n)) & 0xFFFFFFFF
def compress(h, blk):
    w = list(struct.unpack(">16I", blk))
    for i in range(16, 64):
        w.append((w[i-16] + (R(w[i-15], 7) ^ R(w[i-15], 18) ^ w[i-15] >> 3) + w[i-7]
                  + (R(w[i-2], 17) ^ R(w[i-2], 19) ^ w[i-2] >> 10)) & 0xFFFFFFFF)
    a, b, c, d, e, f, g, x = h
    for i in range(64):
        t1 = (x + (R(e, 6) ^ R(e, 11) ^ R(e, 25)) + (e & f ^ ~e & g) + K[i] + w[i]) & 0xFFFFFFFF
        t2 = ((R(a, 2) ^ R(a, 13) ^ R(a, 22)) + (a & b ^ a & c ^ b & c)) & 0xFFFFFFFF
        a, b, c, d, e, f, g, x = (t1 + t2) & 0xFFFFFFFF, a, b, c, (d + t1) & 0xFFFFFFFF, e, f, g
    return [(u + v) & 0xFFFFFFFF for u, v in zip(h, (a, b, c, d, e, f, g, x))]
pad = lambda n: b"\x80" + b"\0" * ((55 - n) % 64) + struct.pack(">Q", 8 * n)
r = remote("127.0.0.1", 6042)
msg = bytes.fromhex(r.recvline().decode().split(": ")[1]); tag = r.recvline().decode().split(": ")[1].strip(); r.recvline()
ext = b";admin=true"
for sl in range(10, 33):
    glue = pad(sl + len(msg)); h = list(struct.unpack(">8I", bytes.fromhex(tag)))
    data = ext + pad(sl + len(msg) + len(glue) + len(ext))
    for i in range(0, len(data), 64): h = compress(h, data[i:i + 64])
    r.sendline(f"verify {(msg + glue + ext).hex()} {struct.pack('>8I', *h).hex()}".encode())
    res = r.recvline().decode().strip()
    if res.startswith("valid"):
        print(f"    secret length {sl}: {res}"); break
PY
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
```
<!-- END demo-kali s42 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s42 -->
```text
$ bash solves/s42_length_extension.sh
secret length 29: valid. FLAG{sha256_state_continues}
[+] FLAG: FLAG{sha256_state_continues}
```
<!-- END demo-kali-output s42 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Glue padding computed without the secret length.
- Sending the message as text when it contains raw `0x80`/zero bytes (send hex).

### Advanced techniques and variations

- SHA-512 (128-byte blocks, 128-bit length field) works the same.
- Flickr API 2009 signature forgery is the classic real case.

## Quick reference

| Clue / situation | First action |
|---|---|
| `H(secret ‖ msg)` tag | Length extension |
| Unknown secret length | Try each length |
