# Single-byte XOR

> **Category:** Cryptography · XOR · **Difficulty:** Beginner · **Owner:** P2 · **Lab demo:** `solves/s13_single_xor.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Repeating-key XOR](../repeating-key-xor/README.md) · [Known-plaintext attack (XOR with file headers)](../known-plaintext-attack/README.md)
> **Practice first:** exercise C13 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Every byte is XORed with the same key byte: 256 possible keys.
- **Objective:** Brute-force the key and recognise the plaintext.
- **Concepts:** XOR properties, scoring candidate plaintexts.
- **Typical difficulty:** Beginner.

## Recognition

- Hex/base64 ciphertext of text-like length; README mentions *XOR* or *one byte*.
- Known prefix: c[0] ⊕ 'F' gives the key immediately.
- Many identical ciphertext bytes where plaintext has spaces → those bytes = key ⊕ 0x20.

## Prerequisites

- `a ^ k ^ k == a`.
- Scoring: count letters/spaces, penalise non-printable bytes.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| CyberChef | *XOR Brute Force* | drag the operations into a recipe |
| xortool | Statistics-based key guess | `xortool -l 1 -c 20 ct.bin` |
| Python | 256-key loop | see the worked example |

### Scripts and automation

- `challenges/shared/scripts/flag_search.py <file>` (finds FLAG{...} even when base64/hex encoded) (tries XOR keys on its own)
- `challenges/shared/scripts/encoding_detector.py <file>` (auto-detects and peels base64/hex/binary/rot layers)

## Solving workflow

1. Decode the container (hex/base64) to bytes.
2. If the flag prefix is known: key = c[0] ⊕ ord('F'); check c[1] ⊕ key == 'L'.
3. Otherwise try all 255 keys and rank by English score; print the top 3.
4. Read the flag.

## Worked example (verified in the local lab)

A hex-encoded English message XORed with one unknown byte.

Challenge files (`public/13/`): `ciphertext.hex`

<!-- BEGIN demo-code s13 -->
_File: `challenges/cryptography/scripts/lab/solves/s13_single_xor.py`_

```python
"""13 Single-byte XOR: 255 possible keys; score each result as English text."""
from common import pub, step, show, find_flag, done
from lablib import printable_score

ct = bytes.fromhex(pub("13", "ciphertext.hex").strip())
show("ciphertext", ct.hex()[:64] + "...")
step("Try every key 1..255, score plaintexts (letters/space good, non-printable bad)")
ranked = sorted(((printable_score(bytes(b ^ k for b in ct)), k) for k in range(1, 256)), reverse=True)
for s, k in ranked[:3]:
    print(f"    key 0x{k:02x} score {s:6.1f}  {bytes(b ^ k for b in ct)[:40]!r}")
k = ranked[0][1]
pt = bytes(b ^ k for b in ct)
done(find_flag(pt))
```
<!-- END demo-code s13 -->

Output of the verified run:

<!-- BEGIN demo-output s13 -->
```text
$ python3 solves/s13_single_xor.py
ciphertext: d7ffe9e9fbfdffbafcf5e8baeef2ffbaeefffbf7a0badcd6dbdde1f5f4ffc5f8...
[*] Try every key 1..255, score plaintexts (letters/space good, non-printable bad)
    key 0x9a score  106.0  b'Message for the team: FLAG{one_byte_two_'
    key 0x9b score  100.0  b'Ldrr`fd!gns!uid!ud`l;!GM@Fznod^cxud^uvn^'
    key 0x86 score   92.0  b'Qyoo}{y<zsn<hty<hy}q&<ZP][gsryC~ehyChksC'
[+] FLAG: FLAG{one_byte_two_hundred_fifty_six_tries}
```
<!-- END demo-output s13 -->

**Why it works:** only the right key produces mostly letters and spaces, so it scores far above the others.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s13 -->
_File: `challenges/cryptography/scripts/lab/solves/s13_single_xor.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 13 Single-byte XOR on Kali: try all 255 keys with perl, keep the output containing the flag format.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
xxd -r -p ../public/13/ciphertext.hex > /tmp/c13.bin
for k in $(seq 1 255); do
  pt=$(perl -0777 -pe "s/(.)/chr(ord(\$1)^$k)/ges" /tmp/c13.bin | tr -d '\0')
  if grep -q 'FLAG{' <<<"$pt"; then printf 'key 0x%02x: %s\n' "$k" "${pt:0:80}"; echo "$pt" > /tmp/c13.txt; fi
done
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' /tmp/c13.txt | head -1)"
```
<!-- END demo-kali s13 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s13 -->
```text
$ bash solves/s13_single_xor.sh
key 0x9a: Message for the team: FLAG{one_byte_two_hundred_fifty_six_tries}
[+] FLAG: FLAG{one_byte_two_hundred_fifty_six_tries}
```
<!-- END demo-kali-output s13 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- XORing the hex text instead of the decoded bytes.
- Scoring only printability (many keys produce printable junk for short texts).

### Advanced techniques and variations

- Detecting which of many ciphertexts is single-byte XOR (highest best score).
- Single-byte ADD/SUB/ROT on bytes: brute-force the same way.

## Quick reference

| Clue / situation | First action |
|---|---|
| Hex blob + XOR hint | 256-key brute force |
| Known `FLAG` | key = c[0] ^ 0x46 |
