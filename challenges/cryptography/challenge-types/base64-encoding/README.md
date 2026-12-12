# Base64 (and nested encodings)

> **Category:** Cryptography · Encoding · **Difficulty:** Beginner · **Owner:** P2 · **Lab demo:** `solves/s08_base64.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Custom encodings (shuffled alphabets)](../custom-encoding/README.md) · [Hexadecimal and byte order](../hex-encoding/README.md)
> **Practice first:** exercise C08 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Encoding (not encryption): 3 bytes → 4 characters from `A-Z a-z 0-9 + /` with `=` padding. Variants: URL-safe (`-_`), no padding, base32/base58/base85.
- **Objective:** Recognise and decode, often many layers deep.
- **Concepts:** Alphabets, padding, layered encodings.
- **Typical difficulty:** Beginner.

## Recognition

- Length multiple of 4, only `[A-Za-z0-9+/=]`; ends with `=`/`==`.
- Starts with `eyJ` (= `{"`), `iVBOR` (PNG), `UEsDB` (ZIP), `H4sI` (gzip), `TVq` (MZ).
- Base32: uppercase + `2-7` + `=`; base58: no `0OIl`; base85: lots of punctuation.

## Prerequisites

- Decoding fixes: add missing `=` padding; replace `-_` with `+/` for URL-safe.
- After decoding, check whether the result is again base64 or another format.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| CyberChef | *Magic* operation finds layers | drag the operations into a recipe |
| `base64 -d` | Shell decode | `base64 -d <<< 'RkxBR3s='` |
| Python `base64` | Loop until it stops decoding | `base64.b64decode(s + '=' * (-len(s) % 4))` |

### Scripts and automation

- `challenges/shared/scripts/encoding_detector.py <file>` (auto-detects and peels base64/hex/binary/rot layers): handles nested layers automatically
- `challenges/shared/scripts/flag_search.py <file>` (finds FLAG{...} even when base64/hex encoded)

## Solving workflow

1. Check the alphabet and length.
2. Decode (fix padding / URL-safe).
3. Look at the result: printable? another encoding? a file (magic bytes)?
4. Repeat until it stops; then search for the flag.

## Worked example (verified in the local lab)

A blob encoded 20 times with a mix of standard and URL-safe base64, sometimes without padding. The solve peels layers until decoding stops.

Challenge files (`public/08/`): `blob.txt`

<!-- BEGIN demo-code s08 -->
_File: `challenges/cryptography/scripts/lab/solves/s08_base64.py`_

```python
"""08 Base64: peel nested layers (standard and URL-safe, with and without padding) until it stops."""
import base64
import binascii
from common import pub, step, show, find_flag, done

data = pub("08", "blob.txt").strip().encode()
show("input length", len(data))
step("Loop: try standard base64, then URL-safe; re-add missing '=' padding each time")
layer = 0
while not find_flag(data):
    padded = data + b"=" * (-len(data) % 4)
    try:
        if b"-" in data or b"_" in data:
            data = base64.urlsafe_b64decode(padded)
            kind = "urlsafe"
        else:
            data = base64.b64decode(padded, validate=True)
            kind = "standard"
    except (binascii.Error, ValueError):
        data = base64.urlsafe_b64decode(padded)
        kind = "urlsafe"
    layer += 1
    if layer <= 3 or find_flag(data):
        print(f"    layer {layer:2d} ({kind:8}) -> {len(data)} bytes: {data[:40]!r}")
show("layers", layer)
done(find_flag(data))
```
<!-- END demo-code s08 -->

Output of the verified run:

<!-- BEGIN demo-output s08 -->
```text
$ python3 solves/s08_base64.py
input length: 9856
[*] Loop: try standard base64, then URL-safe; re-add missing '=' padding each time
    layer  1 (standard) -> 7392 bytes: b'Vm0wd2QyUXlVWGxWV0d4V1YwZDRWMVl3WkRSV01W'
    layer  2 (standard) -> 5544 bytes: b'Vm0wd2QyUXlVWGxWV0d4V1YwZDRWMVl3WkRSV01W'
    layer  3 (standard) -> 4156 bytes: b'Vm0wd2QyUXlVWGxWV0d4V1YwZDRWMVl3WkRSV01W'
    layer 20 (standard) -> 29 bytes: b'FLAG{twenty_layers_of_base64}'
    layers: 20
[+] FLAG: FLAG{twenty_layers_of_base64}
```
<!-- END demo-output s08 -->

**Why it works:** each layer is detected by its alphabet; padding is repaired before decoding.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s08 -->
_File: `challenges/cryptography/scripts/lab/solves/s08_base64.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 08 Nested base64 on Kali: loop base64 -d (fixing URL-safe characters and padding) until the flag appears.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
d=$(tr -d '\n' < ../public/08/blob.txt)
i=0
while ! grep -q 'FLAG{' <<<"$d"; do
  d=$(tr -- '-_' '+/' <<<"$d")                           # URL-safe -> standard alphabet
  while (( ${#d} % 4 )); do d+="="; done                 # restore padding
  d=$(base64 -d <<<"$d"); i=$((i+1))
done
echo "[*] layers: $i"
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' <<<"$d" | head -1)"
```
<!-- END demo-kali s08 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s08 -->
```text
$ bash solves/s08_base64.sh
[*] layers: 20
[+] FLAG: FLAG{twenty_layers_of_base64}
```
<!-- END demo-kali-output s08 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Using `-d` on URL-safe or unpadded data (errors or truncation).
- Treating base64 as encryption and looking for a key.
- Stopping one layer too early.

### Advanced techniques and variations

- base32/base58/base85/base91/base65536: identify by alphabet.
- Base64 with a shuffled alphabet → [Custom encoding](../custom-encoding/README.md).

## Quick reference

| Clue / situation | First action |
|---|---|
| `...==` | base64 -d |
| `-` `_` inside | URL-safe base64 |
| Decodes to base64 again | Loop / CyberChef Magic |
