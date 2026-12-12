# Multi-stage puzzles

> **Category:** Misc · Data · **Difficulty:** Beginner → Intermediate · **Owner:** all · **Lab demo:** `solves/s15_multi_stage.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Encoding chains (data transformation)](../encoding-chains/README.md) · [Morse code in audio](../morse-code-audio/README.md) · [Docker image layers](../docker-image-layers/README.md)
> **Practice first:** exercise M15 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** One artifact hides the next: a file inside a file, a code inside a text, an encoding inside a code. Each stage uses a skill from another guide.
- **Objective:** Identify each stage's format, solve it, and keep notes so you can backtrack.
- **Concepts:** File signatures, appended data, classic codes (Morse, base32), checkpoints.
- **Typical difficulty:** Beginner → Intermediate (difficulty comes from the number of stages).

## Recognition

- Output of one step is clearly not the flag but structured (a code, an archive, a URL).
- Hints in names or images ('radio club').

## Prerequisites

- File triage (magic bytes, appended data).
- The common encodings and codes.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| file / binwalk / unzip | Find and open hidden containers | `unzip -l poster.png` works with data before the zip |
| CyberChef | Build and test a decoding recipe; *Magic* suggests next steps | web app |
| dcode.fr | Identifiers for ciphers, codes, esoteric languages | *Cipher identifier* |

### Scripts and automation

- `challenges/shared/scripts/file_triage.py`
- `challenges/shared/scripts/encoding_detector.py <data>` (peels common layers automatically)

## Solving workflow

1. Triage the artifact; extract anything embedded.
2. Identify the next format by its alphabet or structure.
3. Decode; write down every intermediate result.
4. Repeat until the flag; if stuck, revisit earlier stages for missed clues.

**If that fails:**
- Several possible next steps → try the cheapest first; keep the chain in CyberChef.
- Stuck after a stage → reread the challenge text and file names.

## Worked example (verified in the local lab)

`poster.png`: a picture with a zip appended; the zip's text is Morse; the Morse decodes to base32 of the flag.

Challenge files (`public/15/`): `poster.png`

<!-- BEGIN demo-code s15 -->
_File: `challenges/misc/scripts/lab/solves/s15_multi_stage.py`_

```python
"""15 Multi-stage puzzle: PNG with a ZIP appended -> text in Morse -> base32 -> flag. Identify each stage by
its format, decode, repeat."""
import base64
import io
import zipfile
from common import pub, step, show, done, find_flag

MORSE = {".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E", "..-.": "F", "--.": "G", "....": "H", "..": "I", ".---": "J",
         "-.-": "K", ".-..": "L", "--": "M", "-.": "N", "---": "O", ".--.": "P", "--.-": "Q", ".-.": "R", "...": "S", "-": "T",
         "..-": "U", "...-": "V", ".--": "W", "-..-": "X", "-.--": "Y", "--..": "Z", "..---": "2", "...--": "3", "....-": "4",
         ".....": "5", "-....": "6", "--...": "7", "-...-": "="}
data = pub("15", "poster.png").read_bytes()
iend = data.find(b"IEND") + 8
show("stage 1", f"PNG ends at {iend}, file is {len(data)} bytes; trailing data starts with {data[iend:iend + 4]!r}")
z = zipfile.ZipFile(io.BytesIO(data[iend:]))
text = z.read("radio_log.txt").decode()
show("stage 2 (zip)", z.namelist())
code = text.splitlines()[1]
show("stage 3 (Morse)", code[:60] + "...")
b32 = "".join(MORSE[c] for c in code.split())
show("Morse -> text (base32 alphabet)", b32)
flag = base64.b32decode(b32).decode()
show("stage 4 (base32)", flag)
done(find_flag(flag))
```
<!-- END demo-code s15 -->

Output of the verified run:

<!-- BEGIN demo-output s15 -->
```text
$ python3 solves/s15_multi_stage.py
stage 1: PNG ends at 1971, file is 2305 bytes; trailing data starts with b'PK\x03\x04'
    stage 2 (zip): ['radio_log.txt']
    stage 3 (Morse): .. --.. --. . -.-. .-. ...-- ...-- -. ..... -..- --. -.- -.....
    Morse -> text (base32 alphabet): IZGECR33N5XGKX3TORQWOZK7MF2F6YK7ORUW2ZL5
    stage 4 (base32): FLAG{one_stage_at_a_time}
[+] FLAG: FLAG{one_stage_at_a_time}
```
<!-- END demo-output s15 -->

**Why it works:** each stage announces itself: bytes after IEND, a `PK` signature, dots and dashes, an `A–Z2–7=` alphabet.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s15 -->
_File: `challenges/misc/scripts/lab/solves/s15_multi_stage.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 15 Multi-stage from a Kali terminal: file/binwalk show data after the PNG, unzip reads the appended zip,
# a bash Morse table decodes the text, base32 -d finishes.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=15; P=../public/$N/poster.png
file $P; echo "[*] bytes after IEND: $(( $(stat -c %s $P) - $(grep -boa IEND $P | cut -d: -f1) - 8 ))"
unzip -o -q $P -d /tmp/z$N 2>/dev/null || true; cat /tmp/z$N/radio_log.txt | cut -c1-70
declare -A M=([.-]=A [-...]=B [-.-.]=C [-..]=D [.]=E [..-.]=F [--.]=G [....]=H [..]=I [.---]=J [-.-]=K [.-..]=L [--]=M [-.]=N [---]=O [.--.]=P [--.-]=Q [.-.]=R [...]=S [-]=T [..-]=U [...-]=V [.--]=W [-..-]=X [-.--]=Y [--..]=Z [-----]=0 [.----]=1 [..---]=2 [...--]=3 [....-]=4 [.....]=5 [-....]=6 [--...]=7 [---..]=8 [----.]=9 [..--.-]=_ [-...-]==)
b32=""; for c in $(sed -n 2p /tmp/z$N/radio_log.txt); do b32+="${M[$c]}"; done
echo "[*] Morse -> $b32"
echo "$b32" | base32 -d | tee /tmp/m$N; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/m$N | head -1)"
```
<!-- END demo-kali s15 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s15 -->
```text
$ bash solves/s15_multi_stage.sh
../public/15/poster.png: PNG image data, 360 x 200, 8-bit/color RGB, non-interlaced
[*] bytes after IEND: 334
intercepted transmission:
.. --.. --. . -.-. .-. ...-- ...-- -. ..... -..- --. -.- -..- ...-- - 
[*] Morse -> IZGECR33N5XGKX3TORQWOZK7MF2F6YK7ORUW2ZL5
FLAG{one_stage_at_a_time}
[+] FLAG: FLAG{one_stage_at_a_time}
```
<!-- END demo-kali-output s15 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Losing track of intermediate results.
- Assuming the first decoded text is the end.

### Advanced techniques and variations

- Stages that need outside knowledge (radio frequencies, ISBNs, coordinates).
- Automating long chains with scripts.

## Quick reference

| Clue / situation | First action |
|---|---|
| Data after IEND / `PK` inside | Extract the archive |
| Dots and dashes | Morse |
| `A–Z2–7=` | base32 |
