# File signatures and repairing headers

> **Category:** Digital Forensics · Files · **Difficulty:** Beginner · **Owner:** P1 · **Lab demo:** `solves/s01_file_signatures.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Embedded and appended files (carving)](../embedded-files/README.md) · [Password-protected archives](../archive-password-cracking/README.md)
> **Practice first:** exercise F01 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** A file's type is defined by its magic bytes and internal structure, not its extension. Challenges rename files or damage the magic bytes so tools refuse them.
- **Objective:** Identify the real format and repair it so it opens.
- **Concepts:** Magic bytes, format structure (headers, chunks, trailers), hex editing.
- **Typical difficulty:** Beginner.

## Recognition

- `file` says `data` or a type that contradicts the extension.
- Odd extension (`.dat`, `.bin`, none).
- Readable structure inside (file names, `IHDR`, `PK\x01\x02`, `%%EOF`) despite a broken start.

## Prerequisites

- Common magic: PNG `89 50 4E 47 0D 0A 1A 0A`, JPEG `FF D8 FF`, ZIP `50 4B 03 04` (central dir `50 4B 01 02`, end `50 4B 05 06`), PDF `25 50 44 46`, GIF `47 49 46 38`, ELF `7F 45 4C 46`.
- Structures have more than one signature (header, chunks, trailer): fixing only the first may not be enough.
- Work on a copy and record hashes (`sha256sum`) of the original evidence.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| file / xxd | Real type and raw bytes | `file x; xxd x \| head` |
| hex editor (hexedit, ImHex, HxD) | Fix bytes by hand | `hexedit file` |
| pngcheck | Validates every PNG chunk and CRC | `pngcheck -v image.png` |
| CyberChef | *Detect File Type*, *From Hex* | recipe |

### Scripts and automation

- `challenges/shared/scripts/file_triage.py <file>` (real type by magic bytes, extension mismatch, next steps)
- `challenges/digital-forensics/scripts/carve.py file -x out/` (signature scan + extraction, like binwalk -e)
- `challenges/shared/scripts/flag_search.py <file or folder> -r` (flag in plain/encoded form anywhere)

## Solving workflow

1. `file` + `xxd | head`: what's broken? Compare with the format's expected header.
2. Look for other structures that reveal the format (chunk names, internal signatures, filenames).
3. Fix every damaged signature (header, chunk types, trailer, CRCs if the format checks them).
4. Open/extract the repaired copy; search the content.

**If that fails:**
- PNG with a wrong CRC or IHDR size: recompute CRC (`pngcheck` shows the expected one) or brute-force width/height until the CRC matches.
- Byte-swapped or XOR'd whole file: see crypto [known-plaintext](../../../cryptography/challenge-types/known-plaintext-attack/README.md).

## Worked example (verified in the local lab)

`evidence.dat`: `file` says *data*. The first 4 bytes and the end-of-central-directory signature of a ZIP were zeroed.

Challenge files (`public/01/`): `evidence.dat`

<!-- BEGIN demo-code s01 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s01_file_signatures.py`_

```python
"""01 File signatures: `file` says "data"; the structure (and a filename inside) shows a ZIP with wiped magic bytes."""
from common import pub, workdir, copy, sh, step, show, done, find_flag

w = workdir()
f = copy(pub("01", "evidence.dat"), w)
step("Identify: file + first bytes")
show("file", sh(f"file {f}").split(":", 1)[1])
print("    " + sh(f"xxd {f} | head -3").replace("\n", "\n    ").rstrip())
step("Byte 4 onward matches a ZIP local header (version 0x14, flags, method, time, date, sizes, name 'notes/flag.txt')")
step("Signature search: central directory 'PK\\x01\\x02' is intact; end-of-central-directory 'PK\\x05\\x06' is missing")
data = bytearray(f.read_bytes())
show("PK\\x01\\x02 at", data.find(b"PK\x01\x02"))
show("PK\\x05\\x06 at", data.find(b"PK\x05\x06"))
cd = data.find(b"PK\x01\x02")
# EOCD is the last 22 bytes of a ZIP without a comment
eocd = len(data) - 22
show("bytes at len-22 (expected EOCD)", data[eocd:eocd + 4].hex())
step("Repair: restore PK\\x03\\x04 at 0 and PK\\x05\\x06 at len-22")
data[0:4] = b"PK\x03\x04"
data[eocd:eocd + 4] = b"PK\x05\x06"
fixed = w / "evidence_fixed.zip"
fixed.write_bytes(bytes(data))
show("file", sh(f"file {fixed}").split(":", 1)[1])
print("    " + sh(f"cd {w} && unzip -o {fixed.name}").replace("\n", "\n    ").rstrip())
txt = (w / "notes" / "flag.txt").read_text()
show("notes/flag.txt", txt)
done(find_flag(txt))
```
<!-- END demo-code s01 -->

Output of the verified run:

<!-- BEGIN demo-output s01 -->
```text
$ python3 solves/s01_file_signatures.py
[*] Identify: file + first bytes
    file: data
    00000000: 0000 0000 1400 0000 0800 404b 6e5c cd8e  ..........@Kn\..
    00000010: 40f3 3500 0000 3300 0000 0e00 0000 6e6f  @.5...3.......no
    00000020: 7465 732f 666c 6167 2e74 7874 0b4a 4dce  tes/flag.txt.JM.
[*] Byte 4 onward matches a ZIP local header (version 0x14, flags, method, time, date, sizes, name 'notes/flag.txt')
[*] Signature search: central directory 'PK\x01\x02' is intact; end-of-central-directory 'PK\x05\x06' is missing
    PK\x01\x02 at: 97
    PK\x05\x06 at: -1
    bytes at len-22 (expected EOCD): 00000000
[*] Repair: restore PK\x03\x04 at 0 and PK\x05\x06 at len-22
    file: Zip archive data, at least v2.0 to extract, compression method=deflate
    Archive:  evidence_fixed.zip
      inflating: notes/flag.txt
    notes/flag.txt: Recovered evidence note
FLAG{magic_bytes_dont_lie}
[+] FLAG: FLAG{magic_bytes_dont_lie}
```
<!-- END demo-output s01 -->

**Why it works:** the rest of the ZIP structure (version, method, filename `notes/flag.txt`, central directory) was intact, so restoring the two signatures made `unzip` work.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s01 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s01_file_signatures.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 01 Broken file signatures from a Kali terminal: file + xxd to see the damage, printf | dd to restore the magic bytes.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
W=$(mktemp -d); cp ../public/01/evidence.dat $W/; cd $W
file evidence.dat
xxd evidence.dat | head -2
echo "[*] 'notes/flag.txt' + version/method fields = a ZIP whose PK\\x03\\x04 header was zeroed"
grep -c $'PK\x01\x02' evidence.dat >/dev/null && echo "[*] central directory signature PK 01 02 still present"
eocd=$(( $(stat -c %s evidence.dat) - 22 ))                  # end-of-central-directory = last 22 bytes (no comment)
xxd -s $eocd -l 4 evidence.dat
printf 'PK\x03\x04' | dd of=evidence.dat bs=1 seek=0 conv=notrunc status=none
printf 'PK\x05\x06' | dd of=evidence.dat bs=1 seek=$eocd conv=notrunc status=none
file evidence.dat
unzip -o evidence.dat
cat notes/flag.txt | tee /tmp/f01
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f01 | head -1)"
```
<!-- END demo-kali s01 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s01 -->
```text
$ bash solves/s01_file_signatures.sh
evidence.dat: data
00000000: 0000 0000 1400 0000 0800 404b 6e5c cd8e  ..........@Kn\..
00000010: 40f3 3500 0000 3300 0000 0e00 0000 6e6f  @.5...3.......no
[*] 'notes/flag.txt' + version/method fields = a ZIP whose PK\x03\x04 header was zeroed
[*] central directory signature PK 01 02 still present
0000009d: 0000 0000                                ....
evidence.dat: Zip archive data, at least v2.0 to extract, compression method=deflate
Archive:  evidence.dat
  inflating: notes/flag.txt          
Recovered evidence note
FLAG{magic_bytes_dont_lie}
[+] FLAG: FLAG{magic_bytes_dont_lie}
```
<!-- END demo-kali-output s01 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Trusting the extension.
- Fixing the header but not the trailer/second signature.
- Editing the only copy of the evidence.

### Advanced techniques and variations

- PNG dimension tricks (height reduced to hide content): fix IHDR, recompute CRC.
- Polyglots (valid as two formats at once).

## Quick reference

| Clue / situation | First action |
|---|---|
| `file` says data | xxd; compare with known magic |
| Filename strings inside | It's an archive: fix PK signatures |
