# Binary (bit strings)

> **Category:** Cryptography · Encoding · **Difficulty:** Beginner · **Owner:** P2 · **Lab demo:** `solves/s10_binary.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Hexadecimal and byte order](../hex-encoding/README.md) · [Bitwise transformation chains](../bitwise-transforms/README.md)
> **Practice first:** exercise C10 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Text written as 0/1 bits. Group size is usually 8, but 7-bit ASCII, 5-bit Baudot or reversed bit order appear.
- **Objective:** Find the right grouping and decode.
- **Concepts:** Bit grouping, ASCII is 7-bit, MSB/LSB order.
- **Typical difficulty:** Beginner.

## Recognition

- Only 0 and 1 (maybe spaces).
- Total length **not** a multiple of 8 → try 7 (or 5/6).
- Other two-symbol alphabets (`A/B`, dots/dashes, `.`/`!`) → map to 0/1 (Bacon cipher uses 5-bit groups).

## Prerequisites

- Length mod n test: the right group size divides the length.
- ASCII printable range 32–126 needs only 7 bits.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| CyberChef | *From Binary*, set byte length | drag the operations into a recipe |
| Python | Try group sizes | `bytes(int(s[i:i+7],2) for i in range(0,len(s),7))` |

### Scripts and automation

- `challenges/shared/scripts/encoding_detector.py <file>` (auto-detects and peels base64/hex/binary/rot layers)

## Solving workflow

1. Count bits; check which of 8/7/6/5 divide the length.
2. Decode each candidate; keep the printable one.
3. If nothing is printable, try reversed bit order or inverted bits.

## Worked example (verified in the local lab)

A bit string whose length is not a multiple of 8.

Challenge files (`public/10/`): `bits.txt`

<!-- BEGIN demo-code s10 -->
_File: `challenges/cryptography/scripts/lab/solves/s10_binary.py`_

```python
"""10 Binary: the bit count tells you the group size (here 7-bit ASCII, not 8)."""
from common import pub, step, show, find_flag, done

bits = pub("10", "bits.txt").strip()
show("length", len(bits))
step("Which group sizes divide the length?")
for g in (5, 6, 7, 8):
    print(f"    {g} bits: {'divides' if len(bits) % g == 0 else 'remainder ' + str(len(bits) % g)}")
step("8-bit decode attempt")
show("8-bit", bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits) - 7, 8)))
step("7-bit decode (ASCII is a 7-bit code)")
txt = "".join(chr(int(bits[i:i + 7], 2)) for i in range(0, len(bits), 7))
show("7-bit", txt)
done(find_flag(txt))
```
<!-- END demo-code s10 -->

Output of the verified run:

<!-- BEGIN demo-output s10 -->
```text
$ python3 solves/s10_binary.py
length: 147
[*] Which group sizes divide the length?
    5 bits: remainder 2
    6 bits: remainder 3
    7 bits: divides
    8 bits: remainder 3
[*] 8-bit decode attempt
    8-bit: b'\x8d2\x0c\x7f|\xf2\xf6\xcb\xba\xfe-=/\xe1\xe7\x8fN\x9f'
[*] 7-bit decode (ASCII is a 7-bit code)
    7-bit: FLAG{seven_bit_ascii}
[+] FLAG: FLAG{seven_bit_ascii}
```
<!-- END demo-output s10 -->

**Why it works:** ASCII characters fit in 7 bits, so the encoder dropped the leading zero of each byte.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s10 -->
_File: `challenges/cryptography/scripts/lab/solves/s10_binary.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 10 7-bit binary on Kali: check the length, split into 7-bit groups with fold, convert each with printf.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
b=$(tr -cd '01' < ../public/10/bits.txt)
echo "[*] ${#b} bits; mod 8 = $(( ${#b} % 8 )), mod 7 = $(( ${#b} % 7 ))"
OUT=$(fold -w7 <<<"$b" | while read -r g; do printf "\\x$(printf %02x $((2#$g)))"; done)
echo "[*] decoded: $OUT"
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' <<<"$OUT" | head -1)"
```
<!-- END demo-kali s10 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s10 -->
```text
$ bash solves/s10_binary.sh
[*] 147 bits; mod 8 = 3, mod 7 = 0
[*] decoded: FLAG{seven_bit_ascii}
[+] FLAG: FLAG{seven_bit_ascii}
```
<!-- END demo-kali-output s10 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Forcing 8-bit groups.
- Ignoring a leading/trailing padding bit.

### Advanced techniques and variations

- Baconian cipher (A/B 5-bit), Baudot/ITA2 (5-bit), Manchester-encoded bits in signals.
- Bits hidden in images/audio → forensics steganography.

## Quick reference

| Clue / situation | First action |
|---|---|
| Length % 8 ≠ 0 | Try 7-bit groups |
| Two symbols other than 0/1 | Map to bits; Bacon if 5-bit |
