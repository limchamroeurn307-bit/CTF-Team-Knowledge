# Source verification (finding the original)

> **Category:** OSINT · Verification · **Difficulty:** Beginner → Intermediate · **Owner:** all · **Lab demo:** `solves/s15_source_verification.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Chronolocation (when was it taken?)](../chronolocation/README.md) · [Photo geolocation from metadata (EXIF GPS)](../image-geolocation-exif/README.md) · [Visual geolocation](../visual-geolocation/README.md)
> **Practice first:** exercise O15 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Viral images are often old, cropped or re-uploaded. Reverse image search finds copies; comparing size, crop, metadata and dates identifies the earliest, original version and its author.
- **Objective:** Find the original source and test the claim (date, place, author).
- **Concepts:** Reverse image search, perceptual hashes, re-upload artefacts (smaller, re-compressed, stripped EXIF), provenance.
- **Typical difficulty:** Beginner → Intermediate.

## Recognition

- 'Is this photo really from today?', 'who took it?', a claim attached to a picture.

## Prerequisites

- Only research what the challenge is about. Don't contact, follow or interact with real people; record sources as you go.
- Re-uploads lose resolution and metadata; originals are larger and wider (less cropped).
- Perceptual hashes (aHash/dHash/pHash) stay similar after resizing and re-compression.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Google Lens / TinEye / Yandex / Bing Visual Search | Find other copies (not run here) | upload the image; TinEye can sort by oldest |
| exiftool | Compare dates, software, camera, author | `exiftool -s -Artist -ModifyDate -Software *` |
| ImageMagick compare (PHASH) | Same picture or not | `compare -metric PHASH a.jpg b.jpg null:` |
| InVID / WeVerify | Video keyframes for reverse search | browser plugin |

### Scripts and automation

- `challenges/osint/scripts/exif_gps.py photo.jpg` (decimal GPS, time, camera, map links)
- `challenges/osint/scripts/evidence_logger.py add URL 'note' --file saved.png` (timestamped evidence log with hashes; `md` exports a table)

## Solving workflow

1. Reverse search the image on several engines; save every copy with its URL and date.
2. Confirm which copies are the same picture (visual check, perceptual hash).
3. Order them by date; prefer larger, uncropped, metadata-rich versions.
4. Contact/credit the original author if the task requires; record the chain.

**If that fails:**
- No matches → crop to distinctive parts and search again; search the scene instead (geolocate).
- Edited composites → error level analysis, shadows/lighting consistency.

## Worked example (verified in the local lab)

`viral.jpg` with the caption 'taken yesterday'; three candidate copies saved from a reverse image search.

Challenge files (`public/15/`): `README.txt`, `candidates`, `viral.jpg`

<!-- BEGIN demo-code s15 -->
_File: `challenges/osint/scripts/lab/solves/s15_source_verification.py`_

```python
"""15 Source verification: match the viral image to the candidates with a perceptual hash, then compare
metadata and resolution: the original is the earliest, largest, camera-made version."""
import subprocess
from PIL import Image
from common import pub, step, show, done, find_flag


def dhash(img, n=8):
    g = img.convert("L").resize((n + 1, n)); px = g.load()
    return [px[c, r] > px[c + 1, r] for r in range(n) for c in range(n)]


dist = lambda a, b: sum(x != y for x, y in zip(a, b))
viral = Image.open(pub("15", "viral.jpg"))
show("viral.jpg", f"{viral.size}, EXIF tags: {len(viral.getexif())}")
cands = sorted(pub("15", "candidates").glob("*.jpg"))
step("dHash distance to viral.jpg (0 = same picture, > 20 = different)")
for c in cands:
    meta = subprocess.run(["exiftool", "-s3", "-Artist", "-ModifyDate", "-Software", "-Model", str(c)], capture_output=True, text=True).stdout.split("\n")
    print(f"    {c.name}: distance {dist(dhash(viral), dhash(Image.open(c))):2}  size {Image.open(c).size}  exif {[m for m in meta if m]}")
step("photo_b is identical but an Instagram re-upload. Is it a crop of photo_a? Search crops of a (downscaled 4x)")
a, b = Image.open(cands[0]).reduce(4), dhash(Image.open(cands[1]))
best = min((dist(b, dhash(a.crop((x, y, x + w, y + round(w / 1.4286))))), x * 4, y * 4, w * 4)
           for w in range(200, 301, 5) for x in range(0, 301 - w, 5) for y in range(0, 201 - round(w / 1.4286), 5))
show("best crop of photo_a", f"distance {best[0]} at x={best[1]}, y={best[2]}, width {best[3]}")
artist = subprocess.run(["exiftool", "-s3", "-Artist", str(cands[0])], capture_output=True, text=True).stdout.strip()
show("original: photo_a (2025-11-02, full frame, camera model) by", artist)
done(find_flag("FLAG{" + artist.lower().replace(" ", "_") + "}"))
```
<!-- END demo-code s15 -->

Output of the verified run:

<!-- BEGIN demo-output s15 -->
```text
$ python3 solves/s15_source_verification.py
viral.jpg: (500, 350), EXIF tags: 0
[*] dHash distance to viral.jpg (0 = same picture, > 20 = different)
    photo_a.jpg: distance 15  size (1200, 800)  exif ['Chanthou Pich', '2025:11:02 06:41:10', 'X-T5']
    photo_b.jpg: distance  0  size (800, 560)  exif ['R. Meas', '2026:02:20 19:03:44', 'Instagram']
    photo_c.jpg: distance 33  size (1200, 800)  exif ['Unknown', '2026:03:13 10:00:00']
[*] photo_b is identical but an Instagram re-upload. Is it a crop of photo_a? Search crops of a (downscaled 4x)
    best crop of photo_a: distance 1 at x=80, y=40, width 1020
    original: photo_a (2025-11-02, full frame, camera model) by: Chanthou Pich
[+] FLAG: FLAG{chanthou_pich}
```
<!-- END demo-output s15 -->

**Why it works:** the Instagram copy is identical to the viral image and is itself a crop of photo_a, which is larger, camera-made, signed by its photographer and dated months earlier.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s15 -->
_File: `challenges/osint/scripts/lab/solves/s15_source_verification.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 15 Source verification from a Kali terminal: exiftool compares dates/authors/software/sizes, ImageMagick's
# compare (PHASH metric) shows which candidate is the same picture. (Live: Google Lens, TinEye, Yandex; not run here.)
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/15
exiftool -s -ImageSize -Artist -ModifyDate -Software -Model viral.jpg candidates/*.jpg | grep -v '^$'
for c in candidates/*.jpg; do
  echo "[*] $c vs viral.jpg: PHASH $(compare -metric PHASH "$c" -resize 500x350! viral.jpg null: 2>&1 || true)"
done
orig=$(exiftool -s3 -T -ModifyDate -FileName candidates/*.jpg | sort | head -1 | cut -f2); echo "[*] earliest: $orig"
artist=$(exiftool -s3 -Artist candidates/$orig); echo "[*] photographer: $artist"
echo "[+] FLAG: FLAG{$(echo "$artist" | tr 'A-Z ' 'a-z_')}"
```
<!-- END demo-kali s15 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s15 -->
```text
$ bash solves/s15_source_verification.sh
======== viral.jpg
ImageSize                       : 500x350
======== candidates/photo_a.jpg
ImageSize                       : 1200x800
Artist                          : Chanthou Pich
ModifyDate                      : 2025:11:02 06:41:10
Model                           : X-T5
======== candidates/photo_b.jpg
ImageSize                       : 800x560
Artist                          : R. Meas
ModifyDate                      : 2026:02:20 19:03:44
Software                        : Instagram
======== candidates/photo_c.jpg
ImageSize                       : 1200x800
Artist                          : Unknown
ModifyDate                      : 2026:03:13 10:00:00
    4 image files read
[*] candidates/photo_a.jpg vs viral.jpg: PHASH 5.42062
[*] candidates/photo_b.jpg vs viral.jpg: PHASH 0.424678
[*] candidates/photo_c.jpg vs viral.jpg: PHASH 5.29291
[*] earliest: photo_a.jpg
[*] photographer: Chanthou Pich
[+] FLAG: FLAG{chanthou_pich}
```
<!-- END demo-kali-output s15 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Taking the first search result as the source.
- Trusting EXIF alone (it can be edited): combine with dates of publication.

### Advanced techniques and variations

- C2PA/Content Credentials where available.
- Video: extract keyframes and search each.

## Quick reference

| Clue / situation | First action |
|---|---|
| 'Taken today' claim | Reverse search, sort by oldest |
| Several copies | Largest, earliest, with camera EXIF = likely original |
