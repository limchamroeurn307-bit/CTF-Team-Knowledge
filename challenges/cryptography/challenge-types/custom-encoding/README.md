# Custom encodings (shuffled alphabets)

> **Category:** Cryptography · Encoding · **Difficulty:** Beginner → Intermediate · **Owner:** P2 · **Lab demo:** `solves/s12_custom_encoding.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Base64 (and nested encodings)](../base64-encoding/README.md) · [Monoalphabetic substitution](../substitution-cipher/README.md)
> **Practice first:** exercise C12 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** A standard encoding with a changed alphabet or table (base64 with a shuffled alphabet, custom base-N).
- **Objective:** Recover the alphabet (from the source, or from known plaintext) and map back to the standard encoding.
- **Concepts:** Encoding = lookup table; translation tables.
- **Typical difficulty:** Beginner with the encoder; Intermediate without it.

## Recognition

- Looks like base64 (64 symbols, length multiple of 4) but standard decoding gives garbage.
- Encoder source given with an `ALPHABET` constant.
- Reverse-engineering challenges with a table in `.rodata`.

## Prerequisites

- Base64 mechanics.
- `str.maketrans(custom, standard)` to undo a translation.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| CyberChef | *From Base64* accepts a custom alphabet | drag the operations into a recipe |
| Python | Translate then decode | `b64decode(s.translate(str.maketrans(ALPHA, STD)))` |

### Scripts and automation

- `challenges/shared/scripts/encoding_detector.py <file>` (auto-detects and peels base64/hex/binary/rot layers)

## Solving workflow

1. Read the encoder; copy the alphabet exactly.
2. Translate custom → standard, then decode.
3. No encoder? Use known plaintext: encode `FLAG{` with standard base64 (`RkxBR3`) and align with the start of the ciphertext to learn alphabet entries.

## Worked example (verified in the local lab)

Base64 output translated through a shuffled alphabet; the encoder is provided.

Challenge files (`public/12/`): `encoded.txt`, `encoder.py`

<!-- BEGIN demo-code s12 -->
_File: `challenges/cryptography/scripts/lab/solves/s12_custom_encoding.py`_

```python
"""12 Custom encoding: base64 with a shuffled alphabet. Map it back to the standard one."""
import base64
import re
from common import pub, step, show, find_flag, done

enc = pub("12", "encoded.txt").strip()
src = pub("12", "encoder.py")
show("encoded", enc)
step("Read the encoder: it base64-encodes, then translates STD -> ALPHABET. Invert the translation")
alphabet = re.search(r'ALPHABET = "([^"]+)"', src).group(1)
std = re.search(r'STD = "([^"]+)"', src).group(1)
show("custom alphabet", alphabet)
standard = enc.translate(str.maketrans(alphabet, std))
show("standard base64", standard)
dec = base64.b64decode(standard + "=" * (-len(standard) % 4))
done(find_flag(dec))
```
<!-- END demo-code s12 -->

Output of the verified run:

<!-- BEGIN demo-output s12 -->
```text
$ python3 solves/s12_custom_encoding.py
encoded: 9nOP9HhrMCSJeJOzevlL/CP0iD7z6vlriDXz4gXL6NLl
[*] Read the encoder: it base64-encodes, then translates STD -> ALPHABET. Invert the translation
    custom alphabet: jPsy+vNCU7wd2IEZ19mVGSD4ieM/Y6bx5LfRnzJF0Ak38hqocOWrtXgHpKaBTluQ
    standard base64: RkxBR3tzaHVmZmxlZF9hbHBoYWJldF9zYW1lX21hdGh9
[+] FLAG: FLAG{shuffled_alphabet_same_math}
```
<!-- END demo-output s12 -->

**Why it works:** the translation is a one-to-one table, so the inverse table restores standard base64.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s12 -->
_File: `challenges/cryptography/scripts/lab/solves/s12_custom_encoding.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 12 Custom base64 alphabet on Kali: copy the alphabets from encoder.py, translate back with tr, decode.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/12
ALPHA=$(grep -oP '^ALPHABET = "\K[^"]+' $P/encoder.py)
STD=$(grep -oP '^STD = "\K[^"]+' $P/encoder.py)
OUT=$(tr -- "$ALPHA" "$STD" < $P/encoded.txt | base64 -d)
echo "[*] decoded: $OUT"
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' <<<"$OUT" | head -1)"
```
<!-- END demo-kali s12 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s12 -->
```text
$ bash solves/s12_custom_encoding.sh
[*] decoded: FLAG{shuffled_alphabet_same_math}
[+] FLAG: FLAG{shuffled_alphabet_same_math}
```
<!-- END demo-kali-output s12 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Typos copying the alphabet (copy it programmatically).
- Assuming padding characters were translated too.

### Advanced techniques and variations

- Custom base32/base58/base85 alphabets; alphabets generated from a seed (recover the seed by brute force).
- Known-plaintext table recovery with many samples.

## Quick reference

| Clue / situation | First action |
|---|---|
| base64-looking but garbage | Look for a custom alphabet |
| Encoder given | maketrans back, then decode |
