# Metadata analysis (EXIF and document properties)

> **Category:** Digital Forensics · Files · **Difficulty:** Beginner · **Owner:** P1 · **Lab demo:** `solves/s02_metadata.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [LSB steganography in images](../lsb-steganography/README.md) · [File signatures and repairing headers](../file-signatures/README.md)
> **Practice first:** exercise F02 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Files carry data about themselves: camera model, GPS position, timestamps, author, software, comments.
- **Objective:** Extract every metadata field and spot the unusual one.
- **Concepts:** EXIF/XMP/IPTC in images, document properties (PDF/Office), timestamps.
- **Typical difficulty:** Beginner.

## Recognition

- A photo with a question about *who/where/when*.
- Images or documents with nothing visible in them.
- OSINT location challenges (GPS tags).

## Prerequisites

- EXIF tags live in groups (IFD0, ExifIFD, GPS); some fields (UserComment, XPComment, MakerNotes) are not shown by viewers.
- Office files are ZIPs: `docProps/core.xml` holds author/dates.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| exiftool | All metadata (EXIF, XMP, GPS, comments) | `exiftool -a -G1 file` |
| strings | Quick look at text metadata | `strings -n 8 file` |
| pdfinfo / pdf-parser | PDF metadata and objects | `pdfinfo doc.pdf` |
| unzip | Office docProps | `unzip -p doc.docx docProps/core.xml` |

### Scripts and automation

- `challenges/digital-forensics/scripts/stego_check.py image` (type, appended data, metadata, LSB text)
- `challenges/shared/scripts/flag_search.py <file or folder> -r` (flag in plain/encoded form anywhere)
- OSINT `exif_gps.py` for GPS coordinates → map link

## Solving workflow

1. `exiftool -a -G1 file` (all groups, duplicates included).
2. Read comments, descriptions, author/artist, software, GPS, dates.
3. Decode anything encoded (base64/hex) with the shared `encoding_detector.py`.
4. For documents: also check embedded thumbnails (`exiftool -b -ThumbnailImage`) and revision history.

## Worked example (verified in the local lab)

`photo.jpg` looks like an ordinary photo; the flag is stored in an EXIF field image viewers don't display.

Challenge files (`public/02/`): `photo.jpg`

<!-- BEGIN demo-code s02 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s02_metadata.py`_

```python
"""02 Metadata: read every EXIF/XMP field with exiftool, not just the ones image viewers show."""
from common import pub, sh, step, show, done, find_flag

f = pub("02", "photo.jpg")
step("exiftool shows all metadata groups (-a duplicates, -G group names)")
out = sh(f"exiftool -a -G1 {f}")
for line in out.splitlines():
    if any(k in line for k in ("Make", "Model", "Artist", "Description", "Comment", "Date/Time Original", "Modify Date")):
        print("    " + line)
done(find_flag(out))
```
<!-- END demo-code s02 -->

Output of the verified run:

<!-- BEGIN demo-output s02 -->
```text
$ python3 solves/s02_metadata.py
[*] exiftool shows all metadata groups (-a duplicates, -G group names)
    [IFD0]          Image Description               : Harbour survey photo 17
    [IFD0]          Make                            : LabCam
    [IFD0]          Camera Model Name               : LC-2026
    [IFD0]          Modify Date                     : 2026:03:14 09:26:53
    [IFD0]          Artist                          : Field team
    [IFD0]          User Comment                    : FLAG{exif_remembers_everything}
[+] FLAG: FLAG{exif_remembers_everything}
```
<!-- END demo-output s02 -->

**Why it works:** `UserComment` sits in the Exif sub-IFD; exiftool shows every group with `-a -G1`.

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Using an image viewer's 'properties' (shows a subset).
- Re-saving the image (strips metadata).
- Ignoring the thumbnail (it can show the original, uncropped image).

### Advanced techniques and variations

- MakerNotes (vendor-specific), XMP history, ICC profile text.
- Timestamps across files to build a timeline.

## Quick reference

| Clue / situation | First action |
|---|---|
| Photo/doc, nothing visible | `exiftool -a -G1` |
| GPS tags | Convert to decimal → map (OSINT) |
