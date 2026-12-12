# QR codes and barcodes

> **Category:** Misc · Images · **Difficulty:** Beginner · **Owner:** all · **Lab demo:** `solves/s02_qr.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Encoding chains (data transformation)](../encoding-chains/README.md)
> **Practice first:** exercise M02 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Data in QR, Data Matrix, Aztec or 1D barcodes, often damaged, inverted, split or hidden in frames.
- **Objective:** Get a clean scan (repair if needed) and decode the content.
- **Concepts:** Finder patterns, quiet zone, error correction levels, symbologies.
- **Typical difficulty:** Beginner (scan) to Advanced (manual repair).

## Recognition

- Square of black/white modules with three corner squares (QR).
- Scanners fail: colours inverted, no white border, low resolution, rotated, partial code.

## Prerequisites

- Scanners expect dark modules on a light background with a quiet zone (≥ 4 modules).
- Error correction (L/M/Q/H) restores up to ~7–30% damage, but not missing finder patterns.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| zbarimg | Command-line scanning | `zbarimg --raw code.png` |
| pyzbar + Pillow | Scan with preprocessing in Python | see the worked example |
| QRazyBox | Manual QR repair/analysis in the browser | merricx.github.io/qrazybox |
| CyberChef | Build and test a decoding recipe; *Magic* suggests next steps | web app |

### Scripts and automation

- `challenges/misc/scripts/qr_decode.py image.png` (retries with invert, threshold, upscale, rotation, quiet zone)

## Solving workflow

1. Scan as is.
2. If it fails: invert, threshold to pure black/white, add a white border, upscale, rotate.
3. Still failing: repair the finder patterns (redraw corners) or reconstruct in QRazyBox.
4. Decode the payload (it may be another encoding).

## Worked example (verified in the local lab)

`badge.png` is a QR code with inverted colours (white modules on black).

Challenge files (`public/02/`): `badge.png`

<!-- BEGIN demo-code s02 -->
_File: `challenges/misc/scripts/lab/solves/s02_qr.py`_

```python
"""02 QR codes: scanning fails on an inverted code; invert the colours (and clean up), then decode."""
from common import pub, step, show, done, find_flag
from PIL import Image, ImageOps
from pyzbar.pyzbar import decode

img = Image.open(pub("02", "badge.png")).convert("L")
show("image", f"{img.size} mode {img.mode}")
step("Try to decode as is")
show("results", decode(img))
step("Colours are inverted (white modules on black). Invert and decode again")
res = decode(ImageOps.invert(img))
text = res[0].data.decode() if res else ""
show("decoded", text)
done(find_flag(text))
```
<!-- END demo-code s02 -->

Output of the verified run:

<!-- BEGIN demo-output s02 -->
```text
$ python3 solves/s02_qr.py
image: (264, 264) mode L
[*] Try to decode as is
    results: []
[*] Colours are inverted (white modules on black). Invert and decode again
    decoded: FLAG{invert_then_scan}
[+] FLAG: FLAG{invert_then_scan}
```
<!-- END demo-output s02 -->

**Why it works:** zbar looks for dark-on-light finder patterns; after inversion the same image scans instantly.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s02 -->
_File: `challenges/misc/scripts/lab/solves/s02_qr.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 02 QR code from a Kali terminal: zbarimg fails on the inverted code; invert with ImageMagick and scan again.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/02/badge.png
zbarimg --raw -q $P || echo "[*] zbarimg: nothing decoded (white modules on black)"
convert $P -negate /tmp/m02.png
zbarimg --raw -q /tmp/m02.png | tee /tmp/m02
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/m02 | head -1)"
```
<!-- END demo-kali s02 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s02 -->
```text
$ bash solves/s02_qr.sh
[*] zbarimg: nothing decoded (white modules on black)
FLAG{invert_then_scan}
[+] FLAG: FLAG{invert_then_scan}

[stderr]
Connection Error (Failed to connect to socket /run/dbus/system_bus_socket: No such file or directory)
Connection Null
```
<!-- END demo-kali-output s02 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Scanning a screenshot with heavy compression or scaling (blurry modules).
- Ignoring that the payload is another layer (base64, URL).

### Advanced techniques and variations

- QR split across GIF frames or color channels: extract and combine.
- Reading the format/mask bits by hand for half-destroyed codes.

## Quick reference

| Clue / situation | First action |
|---|---|
| QR doesn't scan | Invert / threshold / border / upscale |
| Missing corners | Redraw finder patterns |
