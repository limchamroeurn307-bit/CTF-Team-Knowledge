# Known-plaintext attack (XOR with file headers)

> **Category:** Cryptography · Encoding / XOR · **Difficulty:** Beginner → Intermediate · **Owner:** P2 · **Lab demo:** `solves/s07_known_plaintext.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Repeating-key XOR](../repeating-key-xor/README.md) · [Single-byte XOR](../single-byte-xor/README.md)
> **Practice first:** exercise C07 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** If you know (or can guess) part of the plaintext, XOR (or subtract) it from the ciphertext to recover the key stream.
- **Objective:** Recover the key from known bytes, then decrypt the rest.
- **Concepts:** XOR is its own inverse: c ⊕ p = k. File formats have fixed headers.
- **Typical difficulty:** Beginner when the format is obvious.

## Recognition

- Encrypted file with a known type (`.png.enc`, `.zip.xor`, `.pdf.enc`).
- Short repeating key mentioned.
- Flag format known (`FLAG{`) → 5 known bytes at the start of the flag.

## Prerequisites

- Common magic bytes: PNG `89 50 4E 47 0D 0A 1A 0A 00 00 00 0D 49 48 44 52`, ZIP `50 4B 03 04`, PDF `%PDF-1.`, JPEG `FF D8 FF`, GIF `GIF89a`.
- If key length ≤ known length, the full key is visible; the key repeats, so look for a period in c ⊕ p.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| CyberChef | Quick manual decoding, chaining operations | Recipe: *From Base64 → ROT13 →* … |
| xortool | Guess key length and key from statistics | `xortool -c 00 file.enc` |
| Python | XOR the header and look for the period | `bytes(a^b for a,b in zip(ct, header))` |
| `file`, `xxd` | Check the decrypted result | `file out.png; xxd out.png \| head` |

### Scripts and automation

- `challenges/shared/scripts/file_triage.py out.bin` (identifies the decrypted file type by magic bytes)
- `challenges/shared/scripts/flag_search.py <file>` (finds FLAG{...} even when base64/hex encoded)

## Solving workflow

1. Guess the plaintext type (file name, README, size).
2. XOR the first bytes with the known header → candidate key stream.
3. Find the period: the smallest *n* where the key stream repeats; that's the key.
4. Decrypt the whole file with the repeating key; verify with `file` / opening it.
5. Read the flag (inside the image/text).

**If that fails:**
- Header shorter than the key: use more known structure (PNG IHDR chunk, ZIP local header fields, trailing `IEND`).
- Unknown type: try the common headers one by one and see which gives a printable/repeating key.

## Worked example (verified in the local lab)

A PNG encrypted with a 12-byte repeating XOR key. Every PNG begins with the same 16 bytes, which reveal the key.

Challenge files (`public/07/`): `README.txt`, `secret.png.enc`

<!-- BEGIN demo-code s07 -->
_File: `challenges/cryptography/scripts/lab/solves/s07_known_plaintext.py`_

```python
"""07 Known-plaintext attack: every PNG starts with the same 16 bytes -> XOR reveals the key."""
from common import pub, step, show, find_flag, done

enc = pub("07", "secret.png.enc", "rb")
show("first 16 encrypted bytes", enc[:16].hex())
step("Known plaintext: PNG signature (8 bytes) + IHDR length/type (8 bytes) are fixed for every PNG")
known = b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR"
ks = bytes(a ^ b for a, b in zip(enc, known))
show("keystream for bytes 0..15", ks.hex())
step("Find the shortest period consistent with the keystream")
for L in range(1, 17):
    if all(ks[i] == ks[i % L] for i in range(16)):
        break
show("period candidate", L)
step("The 16 known bytes can't prove a period > 8; repeating-key XOR keys are often 12-16 bytes. Test lengths")
for L in range(8, 17):
    key = ks[:L] if L <= 16 else None
    dec = bytes(b ^ key[i % L] for i, b in enumerate(enc))
    ok = dec[12:16] == b"IHDR" and b"IEND" in dec
    print(f"    key length {L:2d}: {'IEND found -> valid PNG' if ok else '-'}")
    if ok:
        break
show("key", key.hex())
done(find_flag(dec))
```
<!-- END demo-code s07 -->

Output of the verified run:

<!-- BEGIN demo-output s07 -->
```text
$ python3 solves/s07_known_plaintext.py
first 16 encrypted bytes: 5acf1231d9ce50ee5a2567fd9ad71824
[*] Known plaintext: PNG signature (8 bytes) + IHDR length/type (8 bytes) are fixed for every PNG
    keystream for bytes 0..15: d39f5c76d4c44ae45a2567f0d39f5c76
[*] Find the shortest period consistent with the keystream
    period candidate: 12
[*] The 16 known bytes can't prove a period > 8; repeating-key XOR keys are often 12-16 bytes. Test lengths
    key length  8: -
    key length  9: -
    key length 10: -
    key length 11: -
    key length 12: IEND found -> valid PNG
    key: d39f5c76d4c44ae45a2567f0
[+] FLAG: FLAG{png_header_gives_the_key}
```
<!-- END demo-output s07 -->

**Why it works:** 16 known bytes > 12-byte key, so the whole key appears in c ⊕ header and repeats after 12 bytes.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s07 -->
_File: `challenges/cryptography/scripts/lab/solves/s07_known_plaintext.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 07 Known plaintext on Kali: XOR the first 16 bytes with the PNG header to get the key, decrypt, check.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/07
hdr=89504e470d0a1a0a0000000d49484452                     # every PNG starts with these 16 bytes
ct=$(xxd -p -l 16 $P/secret.png.enc)
ks=$(python3 -c "print(bytes(a^b for a,b in zip(bytes.fromhex('$ct'), bytes.fromhex('$hdr'))).hex())")
echo "[*] key stream from the header: $ks   (repeats after 12 bytes)"
key=${ks:0:24}
xortool-xor -h "$key" -f $P/secret.png.enc > /tmp/c07.png   # xortool-xor: XOR a file with a hex key
file /tmp/c07.png
strings /tmp/c07.png | grep FLAG | tee /tmp/c07.txt
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' /tmp/c07.txt | head -1)"
```
<!-- END demo-kali s07 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s07 -->
```text
$ bash solves/s07_known_plaintext.sh
[*] key stream from the header: d39f5c76d4c44ae45a2567f0d39f5c76   (repeats after 12 bytes)
/tmp/c07.png: PNG image data, 64 x 64, 8-bit/color RGB, non-interlaced
FLAG{png_header_gives_the_key}
[+] FLAG: FLAG{png_header_gives_the_key}
```
<!-- END demo-kali-output s07 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Assuming 8-byte PNG signature is enough for a 12-byte key (use the IHDR bytes too).
- Off-by-one when the key does not start at offset 0 of the file.

### Advanced techniques and variations

- Stream ciphers with a reused key stream (RC4/CTR/ChaCha20 nonce reuse) are broken the same way.
- Crib dragging across two ciphertexts encrypted with the same stream.

## Quick reference

| Clue / situation | First action |
|---|---|
| `*.png.enc` + short key | XOR with PNG header |
| Known flag prefix | c ⊕ `FLAG{` → key bytes |
