# Unicode tricks and zero-width steganography

> **Category:** Misc · Data · **Difficulty:** Beginner → Intermediate · **Owner:** all · **Lab demo:** `solves/s05_zero_width.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Encoding chains (data transformation)](../encoding-chains/README.md)
> **Practice first:** exercise M05 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Text that hides data in invisible characters (zero-width space/joiners, tag characters) or uses look-alike characters (homoglyphs).
- **Objective:** Detect the hidden characters and decode them.
- **Concepts:** Unicode categories (Cf = format), code points, bit encoding with two symbols.
- **Typical difficulty:** Beginner to Intermediate.

## Recognition

- Text length (or byte size) larger than the visible text.
- Cursor 'sticks' when moving through the text; copy-paste behaves oddly.
- Search for a word fails although you see it (homoglyphs).

## Prerequisites

- U+200B ZERO WIDTH SPACE, U+200C/D (non-)joiner, U+2060 word joiner, U+FEFF BOM, U+E0000 tags.
- Two invisible characters → binary; more → base-N or a tool's scheme (stegcloak, 330k zero-width).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Python `unicodedata` | Name every character | `[unicodedata.name(c) for c in text]` |
| hexdump / xxd | See UTF-8 bytes (`e2 80 8b` = U+200B) | `xxd note.txt` |
| zero-width web decoders | Try known schemes quickly | 330k.github.io/misc_tools/unicode_steganography.html |

### Scripts and automation

- `challenges/misc/scripts/zero_width.py text.txt` (lists invisible/look-alike characters, decodes 2-symbol bits and tag characters)

## Solving workflow

1. Compare visible length with real length; dump code points.
2. List the invisible character types and their counts.
3. Two types → bits (try both mappings); tags → ASCII; otherwise identify the tool.
4. Decode bytes; look for the flag.

## Worked example (verified in the local lab)

`note.txt` is a short message with 240 invisible characters inserted after the 20th character.

Challenge files (`public/05/`): `note.txt`

<!-- BEGIN demo-code s05 -->
_File: `challenges/misc/scripts/lab/solves/s05_zero_width.py`_

```python
"""05 Unicode steganography: zero-width characters inside normal text carry bits."""
import unicodedata
from common import pub, step, show, done, find_flag

text = pub("05", "note.txt").read_text(encoding="utf-8")
step("Visible length vs real length, and which non-printing characters appear")
odd = sorted({c for c in text if unicodedata.category(c) == "Cf"})
show("lengths", f"{len(text)} characters, {sum(1 for c in text if c.isprintable())} printable")
show("format characters", [f"U+{ord(c):04X} {unicodedata.name(c)}" for c in odd])
step("Two different zero-width characters -> bits (U+200B = 0, U+200C = 1), 8 per byte")
bits = "".join("0" if c == "​" else "1" for c in text if c in "​‌")
data = bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8))
show("decoded", data)
done(find_flag(data))
```
<!-- END demo-code s05 -->

Output of the verified run:

<!-- BEGIN demo-output s05 -->
```text
$ python3 solves/s05_zero_width.py
[*] Visible length vs real length, and which non-printing characters appear
    lengths: 330 characters, 88 printable
    format characters: ['U+200B ZERO WIDTH SPACE', 'U+200C ZERO WIDTH NON-JOINER']
[*] Two different zero-width characters -> bits (U+200B = 0, U+200C = 1), 8 per byte
    decoded: b'FLAG{invisible_ink_in_unicode}'
[+] FLAG: FLAG{invisible_ink_in_unicode}
```
<!-- END demo-output s05 -->

**Why it works:** two zero-width characters stand for 0 and 1; 8 of them per byte give the flag.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s05 -->
_File: `challenges/misc/scripts/lab/solves/s05_zero_width.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 05 Zero-width characters from a Kali terminal: show them with grep -P / xxd, map U+200B/U+200C to bits with perl.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=../public/05/note.txt
echo "[*] bytes: $(wc -c < $N), visible characters: $(perl -CSD -pe 's/[\x{200b}\x{200c}]//g' $N | wc -m)"
grep -obP '\x{200b}|\x{200c}' $N | head -2
xxd $N | sed -n 2p
perl -CSD -ne 'print map { $_ eq "\x{200b}" ? 0 : 1 } /([\x{200b}\x{200c}])/g' $N > /tmp/m05.bits
echo "[*] $(wc -c < /tmp/m05.bits) bits"
perl -ne 'print pack("B*", $_)' /tmp/m05.bits | tee /tmp/m05; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/m05 | head -1)"
```
<!-- END demo-kali s05 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s05 -->
```text
$ bash solves/s05_zero_width.sh
[*] bytes: 810, visible characters: 90
20:​
23:‌
00000010: 6e67 2074 e280 8be2 808c e280 8be2 808b  ng t............
[*] 240 bits
FLAG{invisible_ink_in_unicode}
[+] FLAG: FLAG{invisible_ink_in_unicode}
```
<!-- END demo-kali-output s05 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Opening and re-saving the text in an editor that strips invisible characters.
- Using only one mapping (0/1 might be swapped).

### Advanced techniques and variations

- Whitespace steganography (trailing spaces/tabs: snow).
- Homoglyph encoding (Latin vs Cyrillic letters as bits).

## Quick reference

| Clue / situation | First action |
|---|---|
| Text bigger than it looks | Dump code points |
| 2 kinds of zero-width chars | Bits, try both mappings |
