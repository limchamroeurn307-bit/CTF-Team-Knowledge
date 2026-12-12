# Hexadecimal and byte order

> **Category:** Cryptography · Encoding · **Difficulty:** Beginner · **Owner:** P2 · **Lab demo:** `solves/s09_hex.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Base64 (and nested encodings)](../base64-encoding/README.md) · [Binary (bit strings)](../binary-encoding/README.md)
> **Practice first:** exercise C09 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Bytes written as two hex digits each. The trap is usually **byte order** (endianness) or word grouping.
- **Objective:** Decode hex correctly, including little-endian words from memory dumps.
- **Concepts:** Hex ↔ bytes, little vs big endian, word sizes.
- **Typical difficulty:** Beginner.

## Recognition

- Only `0-9a-f` (even length), optional `0x` prefixes or spaces.
- `0x47414c46` = bytes `GALF` read naively, i.e. `FLAG` reversed → little-endian 32-bit words.
- Hint words: *dump*, *uint32*, *x86*, *register*, *memory*.

## Prerequisites

- x86/ARM store integers little-endian: 0x11223344 is stored as `44 33 22 11`.
- `bytes.fromhex`, `int.to_bytes(4, 'little')`.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| CyberChef | *From Hex*, *Swap endianness* | drag the operations into a recipe |
| `xxd -r -p` | Hex text → binary | `xxd -r -p dump.hex out.bin` |
| Python `struct` | Unpack words | `struct.pack('<7I', *words)` |

### Scripts and automation

- `challenges/shared/scripts/encoding_detector.py <file>` (auto-detects and peels base64/hex/binary/rot layers)
- `challenges/shared/scripts/file_triage.py` after converting to binary

## Solving workflow

1. Strip prefixes/spaces; decode as bytes.
2. Garbage or reversed groups? Reverse each 2/4/8-byte word.
3. Check the result for the flag or a file header.

## Worked example (verified in the local lab)

A memory dump of a `uint32_t` array printed as hex words. Decoding the digits as written gives `GALFtil{...`.

Challenge files (`public/09/`): `README.txt`, `dump.txt`

<!-- BEGIN demo-code s09 -->
_File: `challenges/cryptography/scripts/lab/solves/s09_hex.py`_

```python
"""09 Hexadecimal: decoding hex 'as read' gives garbage when the data is little-endian words."""
import struct
from common import pub, step, show, find_flag, done

words = pub("09", "dump.txt").split()
show("words", " ".join(words[:4]) + " ...")
step("Naive: concatenate the hex digits")
naive = bytes.fromhex("".join(w[2:] for w in words))
show("naive", naive)
step("x86 stores uint32 little-endian: reverse the bytes of each word")
fixed = b"".join(struct.pack("<I", int(w, 16)) for w in words)
show("little-endian", fixed)
done(find_flag(fixed))
```
<!-- END demo-code s09 -->

Output of the verified run:

<!-- BEGIN demo-output s09 -->
```text
$ python3 solves/s09_hex.py
words: 0x47414c46 0x74696c7b 0x5f656c74 0x69646e65 ...
[*] Naive: concatenate the hex digits
    naive: b'GALFtil{_eltidnew_nasdro\x00\x00\x00}'
[*] x86 stores uint32 little-endian: reverse the bytes of each word
    little-endian: b'FLAG{little_endian_words}\x00\x00\x00'
[+] FLAG: FLAG{little_endian_words}
```
<!-- END demo-output s09 -->

**Why it works:** each 32-bit word must be converted back to bytes in little-endian order.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s09 -->
_File: `challenges/cryptography/scripts/lab/solves/s09_hex_endianness.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 09 Little-endian hex words on Kali: reverse the 4 bytes of each 32-bit word, then xxd -r -p.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cat ../public/09/dump.txt
echo "[*] naive decode: $(tr -d ' ' < ../public/09/dump.txt | sed 's/0x//g' | xxd -r -p | tr -d '\0')"
OUT=$(for w in $(cat ../public/09/dump.txt); do echo "${w#0x}" | sed 's/../& /g' | awk '{print $4 $3 $2 $1}'; done | xxd -r -p | tr -d '\0')
echo "[*] per-word byte swap: $OUT"
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' <<<"$OUT" | head -1)"
```
<!-- END demo-kali s09 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s09 -->
```text
$ bash solves/s09_hex_endianness.sh
0x47414c46 0x74696c7b 0x5f656c74 0x69646e65 0x775f6e61 0x7364726f 0x0000007d
[*] naive decode: GALFtil{_eltidnew_nasdro}
[*] per-word byte swap: FLAG{little_endian_words}
[+] FLAG: FLAG{little_endian_words}
```
<!-- END demo-kali-output s09 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Reversing the whole string instead of each word.
- Odd-length hex (missing leading zero).

### Advanced techniques and variations

- 64-bit words, mixed endianness (network order in packet dumps).
- Hex inside other encodings (`\x41`, `%41`, `&#x41;`).

## Quick reference

| Clue / situation | First action |
|---|---|
| `0x...` words, letters reversed in groups of 4 | Little-endian uint32 |
| Plain hex string | `bytes.fromhex` |
