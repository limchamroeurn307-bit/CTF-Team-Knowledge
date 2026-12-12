# LSB steganography in images

> **Category:** Digital Forensics · Steganography · **Difficulty:** Beginner → Intermediate · **Owner:** P1 · **Lab demo:** `solves/s03_lsb.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Metadata analysis (EXIF and document properties)](../metadata-analysis/README.md) · [Embedded and appended files (carving)](../embedded-files/README.md)
> **Practice first:** exercise F03 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Data hidden in the least significant bit of pixel values: invisible to the eye, recoverable bit by bit.
- **Objective:** Find which channel/bit/order holds data and decode it.
- **Concepts:** Bit planes, channel order, MSB-first vs LSB-first packing.
- **Typical difficulty:** Beginner (tools) to Intermediate (unusual orders).

## Recognition

- PNG/BMP (lossless) with no metadata or appended data.
- Challenge says *hidden in plain sight*, *pixels*, *bits*.
- Bit-plane 0 of a channel looks noisy at the top and clean below (data region).

## Prerequisites

- Pixel = (R, G, B[, A]) bytes; LSB = value & 1.
- Hidden bytes are usually 8 consecutive LSBs, MSB first; sometimes R,G,B interleaved.
- JPEG is lossy: LSB stego there uses DCT coefficients (steghide/outguess/jsteg).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| zsteg | Tries many LSB variants on PNG/BMP | `zsteg -a image.png` |
| StegSolve / stegonline | View bit planes | open image → browse planes |
| steghide / stegseek | JPEG/BMP/WAV with password; stegseek cracks it | `stegseek photo.jpg rockyou.txt` |
| Python + Pillow | Custom extraction | see the worked example |

### Scripts and automation

- `challenges/digital-forensics/scripts/stego_check.py image` (type, appended data, metadata, LSB text) (LSB of R/G/B/A/RGB, both bit orders)
- `challenges/shared/scripts/flag_search.py <file or folder> -r` (flag in plain/encoded form anywhere)

## Solving workflow

1. Rule out the easy cases first (metadata, appended data): `stego_check.py`.
2. Run `zsteg -a` (PNG/BMP) or look at bit planes.
3. Extract the promising variant; decode; search for the flag.
4. JPEG: try `steghide extract` with empty password, then `stegseek` with a wordlist.

**If that fails:**
- Data only in a region or every n-th pixel: inspect bit planes visually.
- Bit 1 or 2 instead of 0; column-major order.

## Worked example (verified in the local lab)

`holiday.png`: the flag's bits are in the red channel's LSBs, row by row, MSB first.

Challenge files (`public/03/`): `holiday.png`

<!-- BEGIN demo-code s03 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s03_lsb.py`_

```python
"""03 LSB steganography: collect the least significant bit of each channel and look for text."""
from common import pub, step, show, done, find_flag
from PIL import Image

img = Image.open(pub("03", "holiday.png")).convert("RGB")
px = list(img.get_flattened_data() if hasattr(img, "get_flattened_data") else img.getdata())
show("image", f"{img.size[0]}x{img.size[1]} {img.mode}")
step("Try the LSB plane of each channel (and all three interleaved), bits MSB-first, row by row")
cands = {"R": [p[0] & 1 for p in px], "G": [p[1] & 1 for p in px], "B": [p[2] & 1 for p in px],
         "RGB": [c & 1 for p in px for c in p]}
best = None
for name, bits in cands.items():
    data = bytes(int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, 8 * 400, 8))
    printable = sum(32 <= b < 127 for b in data[:64])
    print(f"    {name:3}: {printable:2}/64 printable  {data[:40]!r}")
    if find_flag(data):
        best = data
done(find_flag(best))
```
<!-- END demo-code s03 -->

Output of the verified run:

<!-- BEGIN demo-output s03 -->
```text
$ python3 solves/s03_lsb.py
image: 320x200 RGB
[*] Try the LSB plane of each channel (and all three interleaved), bits MSB-first, row by row
    R  : 42/64 printable  b'FLAG{least_significant_but_most_importan'
    G  :  0/64 printable  b'\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff'
    B  :  0/64 printable  b'\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff'
    RGB:  5/64 printable  b'}\xb7\xfb}\xbf\xdb}\xb6\xdf}\xb7\xff\x7f\xfe\xff\x7f\xbf\xdb\x7f\xb7\xdf\x7f\xb6\xdf\x7f\xf6\xff\x7f\xf7\xdb}\xff\xff\x7f\xf6\xff\x7f\xbe\xdf\x7f'
[+] FLAG: FLAG{least_significant_but_most_important}
```
<!-- END demo-output s03 -->

**Why it works:** only the red-channel variant produces printable text; green/blue LSBs are untouched (all 1s from the picture).

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Re-saving or converting the image before analysis.
- Trying LSB on JPEG pixels (compression destroys it).
- Packing bits in the wrong order.

### Advanced techniques and variations

- Palette-based stego (GIF/PNG-8), alpha-channel data, audio LSB (WAV), spectrogram images (audio → Sonic Visualiser).

## Quick reference

| Clue / situation | First action |
|---|---|
| Lossless image, nothing else found | `zsteg -a` / stego_check.py |
| JPEG | steghide / stegseek |
