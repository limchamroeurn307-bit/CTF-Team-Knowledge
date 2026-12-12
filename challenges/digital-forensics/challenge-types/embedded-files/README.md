# Embedded and appended files (carving)

> **Category:** Digital Forensics · Files · **Difficulty:** Beginner · **Owner:** P1 · **Lab demo:** `solves/s04_embedded.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [File signatures and repairing headers](../file-signatures/README.md) · [Password-protected archives](../archive-password-cracking/README.md)
> **Practice first:** exercise F04 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** One file hides another: appended after the end marker, concatenated, or embedded in a container.
- **Objective:** Find the inner file's signature and extract it.
- **Concepts:** End markers (JPEG `FF D9`, PNG `IEND`), signature scanning, carving.
- **Typical difficulty:** Beginner.

## Recognition

- File size larger than the image needs.
- A second magic number in `xxd`/`strings` (`PK`, `%PDF`, `Rar!`).
- `unzip` on an image works (with *extra bytes* warning).

## Prerequisites

- Viewers stop at the end marker; anything after is ignored but still there.
- ZIP readers find the archive from its end, so `unzip image.jpg` often works directly.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| binwalk / foremost | Find and carve embedded files | `binwalk -e file` · `foremost -i file -o out` |
| file / xxd | Real type and raw bytes | `file x; xxd x \| head` |
| dd | Cut bytes from an offset | `dd if=x of=y bs=1 skip=7950` |
| 7z | Opens many containers/offsets | `7z l file` |

### Scripts and automation

- `challenges/digital-forensics/scripts/carve.py file -x out/` (signature scan + extraction, like binwalk -e)
- `challenges/digital-forensics/scripts/stego_check.py image` (type, appended data, metadata, LSB text)
- `challenges/shared/scripts/file_triage.py <file>` (real type by magic bytes, extension mismatch, next steps)

## Solving workflow

1. Scan for signatures (`carve.py` / `binwalk`).
2. Note offsets beyond the main file's end.
3. Extract (`carve.py -x`, `binwalk -e`, `foremost`, or `dd`).
4. Repeat on what you extract (nesting).

## Worked example (verified in the local lab)

`cat.jpg` is a real JPEG, but the file continues after the `FF D9` end marker.

Challenge files (`public/04/`): `cat.jpg`

<!-- BEGIN demo-code s04 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s04_embedded.py`_

```python
"""04 Embedded files: a ZIP appended after the JPEG's end marker (FF D9). Find signatures, carve, extract."""
from common import pub, workdir, copy, sh, step, show, done, find_flag

w = workdir()
f = copy(pub("04", "cat.jpg"), w)
data = f.read_bytes()
step("The JPEG ends at FF D9, but the file continues")
end = data.find(b"\xff\xd9") + 2
show("file size", len(data))
show("JPEG end marker at", end)
step("Signature scan (what binwalk does): look for known magic bytes after the image")
for name, sig in (("ZIP local header", b"PK\x03\x04"), ("PNG", b"\x89PNG"), ("PDF", b"%PDF"), ("7z", b"7z\xbc\xaf")):
    pos = data.find(sig, end)
    if pos != -1:
        show(name, f"at offset {pos}")
step("Carve with foremost (or simply unzip: it finds the ZIP from its end)")
sh(f"foremost -q -t zip -i {f} -o {w}/carved")
show("foremost carved", sorted(p.name for p in (w / "carved").rglob("*.zip")))
print("    " + sh(f"cd {w} && unzip -o {f.name}").strip().replace("\n", "\n    "))
txt = (w / "secret" / "flag.txt").read_text()
show("secret/flag.txt", txt)
done(find_flag(txt))
```
<!-- END demo-code s04 -->

Output of the verified run:

<!-- BEGIN demo-output s04 -->
```text
$ python3 solves/s04_embedded.py
[*] The JPEG ends at FF D9, but the file continues
    file size: 8116
    JPEG end marker at: 7950
[*] Signature scan (what binwalk does): look for known magic bytes after the image
    ZIP local header: at offset 7950
[*] Carve with foremost (or simply unzip: it finds the ZIP from its end)
    foremost carved: []
    Archive:  cat.jpg
      inflating: secret/flag.txt         
    warning [cat.jpg]:  7950 extra bytes at beginning or within zipfile
      (attempting to process anyway)
    secret/flag.txt: FLAG{there_is_a_zip_after_the_jpeg}
[+] FLAG: FLAG{there_is_a_zip_after_the_jpeg}
```
<!-- END demo-output s04 -->

**Why it works:** the bytes after the JPEG are a complete ZIP; carving (or `unzip` directly) extracts `secret/flag.txt`.

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Stopping at the first file found.
- binwalk false positives in compressed data: verify each hit.
- Extracted archive is password-protected: go to [archive cracking](../archive-password-cracking/README.md).

### Advanced techniques and variations

- Files hidden in slack space or alternate data streams (NTFS ADS).
- Matryoshka challenges: script the extract-identify loop.

## Quick reference

| Clue / situation | First action |
|---|---|
| Image bigger than expected | carve.py / binwalk |
| `PK` after `FF D9` | unzip the image |
