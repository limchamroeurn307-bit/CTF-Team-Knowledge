# CBC padding oracle

> **Category:** Cryptography · Oracles & side channels · **Difficulty:** Intermediate → Advanced · **Owner:** P2 · **Lab demo:** `solves/s41_padding_oracle.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [ECB byte-at-a-time (chosen-plaintext)](../ecb-byte-at-a-time/README.md) · [Textbook RSA malleability (decryption oracle)](../rsa-malleability/README.md) · [Timing side channels](../timing-side-channel/README.md)
> **Practice first:** exercise C41 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** If a server reveals whether CBC padding is valid, an attacker can decrypt any ciphertext byte by byte by forging the previous block.
- **Objective:** Use the yes/no padding answer to learn each intermediate byte D(C)[i], then P = D(C) ⊕ C_prev.
- **Concepts:** CBC decryption, PKCS#7, adaptive chosen-ciphertext attacks.
- **Typical difficulty:** Intermediate → Advanced.

## Recognition

- Different responses (message, status code, time) for bad padding vs. other errors.
- Token/cookie that is IV‖CBC ciphertext (length multiple of 16).
- No MAC, or MAC checked after padding.

## Prerequisites

- CBC: Pᵢ = D(Cᵢ) ⊕ Cᵢ₋₁.
- Valid PKCS#7 tail `01`, `02 02`, …

## Tools

| Tool | When / why | Key command |
|---|---|---|
| pwntools | Scripted talk to `nc` oracle services | `r = remote(host, port); r.sendline(...); r.recvline()` |
| PadBuster | Classic Kali tool for HTTP padding oracles | `padbuster URL ENC 16 -encoding 0` |
| python-paddingoracle | Library for custom oracles | subclass `PaddingOracle` |

### Scripts and automation

- Web version of the same bug: [Web cryptography mistakes](../../../web/challenge-types/web-cryptography-mistakes/README.md)

## Solving workflow

1. Confirm the oracle: flip the last byte of the second-to-last block and watch the response change.
2. For each block Cᵢ, from the last byte back: try 256 values of the forged previous byte until padding is valid.
3. intermediate = guess ⊕ pad; set later bytes to produce the next pad value.
4. P = intermediate ⊕ real previous block; strip padding.

**If that fails:**
- Encrypt arbitrary plaintext (CBC-R): choose intermediate values backwards from a random last block.
- Oracle is timing-based → combine with timing measurements.

## Worked example (verified in the local lab)

Service on port 6041 prints the flag as IV‖AES-CBC and answers `check <hex>` with `ok` or `bad padding`.

Challenge files (`public/41/`): `README.txt`

<!-- BEGIN demo-code s41 -->
_File: `challenges/cryptography/scripts/lab/solves/s41_padding_oracle.py`_

```python
"""41 CBC padding oracle: 'ok'/'bad padding' reveals whether a decrypted block ends in valid PKCS#7.
Forge the previous block byte by byte to learn each intermediate value D(C)[i], then P = D(C) XOR C_prev."""
from common import Remote, step, show, done, find_flag

r = Remote(6041)
blob = bytes.fromhex(r.recvline().split(": ")[1]); r.recvline()
blocks = [blob[i:i + 16] for i in range(0, len(blob), 16)]
show("blocks", f"IV + {len(blocks) - 1} ciphertext blocks")
oracle = lambda prev, cur: r.ask("check " + (prev + cur).hex()) == "ok"
pt = b""
for bi in range(1, len(blocks)):
    inter = bytearray(16)
    for pad in range(1, 17):
        i = 16 - pad
        for g in range(256):
            fake = bytearray(16)
            fake[i] = g
            for j in range(i + 1, 16):
                fake[j] = inter[j] ^ pad
            if oracle(bytes(fake), blocks[bi]):
                if pad == 1:                              # rule out an accidental \x02\x02 ending
                    fake[i - 1] ^= 1
                    if not oracle(bytes(fake), blocks[bi]):
                        continue
                inter[i] = g ^ pad
                break
    pt += bytes(a ^ b for a, b in zip(inter, blocks[bi - 1]))
    print(f"    block {bi}: {pt[-16:]!r}")
pt = pt[:-pt[-1]]
show("plaintext", pt)
done(find_flag(pt))
```
<!-- END demo-code s41 -->

Output of the verified run:

<!-- BEGIN demo-output s41 -->
```text
$ python3 solves/s41_padding_oracle.py
blocks: IV + 3 ciphertext blocks
    block 1: b'FLAG{padding_err'
    block 2: b'ors_leak_plainte'
    block 3: b'xt}\r\r\r\r\r\r\r\r\r\r\r\r\r'
    plaintext: b'FLAG{padding_errors_leak_plaintext}'
[+] FLAG: FLAG{padding_errors_leak_plaintext}
```
<!-- END demo-output s41 -->

**Why it works:** each valid-padding answer pins one intermediate byte; 256 tries per byte at most, so a few thousand queries decrypt the flag.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s41 -->
_File: `challenges/cryptography/scripts/lab/solves/s41_padding_oracle.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 41 CBC padding oracle with pwntools (preinstalled on Kali). padbuster does the same for HTTP targets;
# this oracle is a raw TCP service, so a short script is the practical tool.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
python3 - <<'PY' | tee /tmp/pt.txt
from pwn import remote, context
context.log_level = "error"
r = remote("127.0.0.1", 6041)
blob = bytes.fromhex(r.recvline().decode().split(": ")[1]); r.recvline()
B = [blob[i:i + 16] for i in range(0, len(blob), 16)]
ok = lambda prev, cur: (r.sendline(b"check " + (prev + cur).hex().encode()), r.recvline().strip() == b"ok")[1]
pt = b""
for k in range(1, len(B)):
    inter = bytearray(16)
    for pad in range(1, 17):
        i = 16 - pad
        for g in range(256):
            f = bytearray(16); f[i] = g
            for j in range(i + 1, 16): f[j] = inter[j] ^ pad
            if ok(bytes(f), B[k]):
                if pad == 1:
                    f[i - 1] ^= 1                       # make sure it was really \x01
                    if not ok(bytes(f), B[k]): continue
                inter[i] = g ^ pad; break
    pt += bytes(a ^ b for a, b in zip(inter, B[k - 1]))
print(pt[:-pt[-1]].decode())
PY
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
```
<!-- END demo-kali s41 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s41 -->
```text
$ bash solves/s41_padding_oracle.sh
FLAG{padding_errors_leak_plaintext}
[+] FLAG: FLAG{padding_errors_leak_plaintext}
```
<!-- END demo-kali-output s41 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- False positive on the last byte when the real plaintext ends in `02 02`: re-check by changing the byte before it.
- Forgetting the IV is the previous block for the first block.

### Advanced techniques and variations

- Vaudenay (2002), POODLE (SSLv3), Lucky13 (timing).
- Encrypt-then-MAC prevents it.

## Quick reference

| Clue / situation | First action |
|---|---|
| bad padding vs other error | Padding oracle, byte by byte |
| HTTP target | PadBuster |
