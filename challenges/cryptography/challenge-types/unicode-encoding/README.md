# ASCII and Unicode representations

> **Category:** Cryptography · Encoding · **Difficulty:** Beginner · **Owner:** P2 · **Lab demo:** `solves/s11_unicode.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Base64 (and nested encodings)](../base64-encoding/README.md) · [Hexadecimal and byte order](../hex-encoding/README.md)
> **Practice first:** exercise C11 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** The same characters written in different representations: decimal codes, `\uXXXX` escapes, HTML entities, fullwidth or look-alike characters.
- **Objective:** Normalise every piece to plain text.
- **Concepts:** Code points, escapes, Unicode normalisation (NFKC).
- **Typical difficulty:** Beginner.

## Recognition

- Numbers 32–126 separated by spaces (decimal ASCII).
- `\u0066`, `&#102;`, `%66`, `U+0066`.
- Text that *looks* normal but doesn't match (`ＦＬＡＧ` fullwidth, Cyrillic `А`): search fails, byte length is larger.

## Prerequisites

- `chr`/`ord`; Python `unicodedata.normalize('NFKC', s)` maps fullwidth and compatibility characters to ASCII.
- `codecs.decode(s, 'unicode_escape')`, `html.unescape`, `urllib.parse.unquote`.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| CyberChef | *From Decimal*, *Unescape Unicode*, *From HTML Entity* | drag the operations into a recipe |
| Python `unicodedata` | Name and normalise characters | `[unicodedata.name(c) for c in s]` |

### Scripts and automation

- `challenges/shared/scripts/encoding_detector.py <file>` (auto-detects and peels base64/hex/binary/rot layers)
- `challenges/shared/scripts/strings_analyzer.py` (reports non-ASCII characters)

## Solving workflow

1. Split the message into parts by representation.
2. Decode each with the matching function.
3. Normalise with NFKC and check for invisible characters (zero-width).
4. Join and read.

## Worked example (verified in the local lab)

One message mixing decimal codes, `\u` escapes and fullwidth characters.

Challenge files (`public/11/`): `README.txt`, `message.txt`

<!-- BEGIN demo-code s11 -->
_File: `challenges/cryptography/scripts/lab/solves/s11_unicode.py`_

```python
"""11 ASCII and Unicode: decimal codes, \\u escapes and fullwidth characters, normalised with NFKC."""
import codecs
import unicodedata
from common import pub, step, show, find_flag, done

msg = pub("11", "message.txt").strip()
show("message", msg)
parts = [p.strip() for p in msg.split("|")]
step("Part 1: space-separated decimal -> ASCII")
p1 = "".join(chr(int(x)) for x in parts[0].split())
step("Part 2: \\uXXXX escapes -> unicode_escape codec")
p2 = codecs.decode(parts[1], "unicode_escape")
step("Part 3: fullwidth forms (U+FF01..U+FF5E) look like ASCII but aren't; NFKC maps them back")
show("part 3 code points", [hex(ord(c)) for c in parts[2][:4]])
p3 = unicodedata.normalize("NFKC", parts[2])
p4 = chr(int(parts[3]))
for i, p in enumerate((p1, p2, p3, p4), 1):
    show(f"part {i}", p)
flag = p1 + p2 + p3 + p4
done(find_flag(flag))
```
<!-- END demo-code s11 -->

Output of the verified run:

<!-- BEGIN demo-output s11 -->
```text
$ python3 solves/s11_unicode.py
message: 70 76 65 71 123 | \u006e\u006f\u0072\u006d\u0061\u006c\u0069\u007a | ｅ＿ｂｅｆｏｒｅ＿ｙｏｕ＿ｒｅａｄ | 125
[*] Part 1: space-separated decimal -> ASCII
[*] Part 2: \uXXXX escapes -> unicode_escape codec
[*] Part 3: fullwidth forms (U+FF01..U+FF5E) look like ASCII but aren't; NFKC maps them back
    part 3 code points: ['0xff45', '0xff3f', '0xff42', '0xff45']
    part 1: FLAG{
    part 2: normaliz
    part 3: e_before_you_read
    part 4: }
[+] FLAG: FLAG{normalize_before_you_read}
```
<!-- END demo-output s11 -->

**Why it works:** each representation needs its own decoder; NFKC turns fullwidth letters into ASCII.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s11 -->
_File: `challenges/cryptography/scripts/lab/solves/s11_unicode.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 11 Mixed representations on Kali: printf for decimal and \u escapes, uconv (ICU) for fullwidth -> ASCII.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
IFS='|' read -r p1 p2 p3 p4 < ../public/11/message.txt
a=$(for n in $p1; do printf "\\x$(printf %x "$n")"; done)                   # decimal ASCII codes
b=$(printf '%b' "$(echo $p2)")                                               # \uXXXX escapes
c=$(echo $p3 | uconv -x Any-NFKC)                                            # fullwidth letters -> ASCII
d=$(printf "\\x$(printf %x $(echo $p4))")
echo "[*] parts: $a | $b | $c | $d"
echo "[+] FLAG: $a$b$c$d"
```
<!-- END demo-kali s11 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s11 -->
```text
$ bash solves/s11_unicode.sh
[*] parts: FLAG{ | normaliz | e_before_you_read | }
[+] FLAG: FLAG{normalize_before_you_read}
```
<!-- END demo-kali-output s11 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Copy-pasting text through an editor that silently changes characters.
- Missing zero-width characters (U+200B/C/D) that carry hidden bits.

### Advanced techniques and variations

- Homoglyph attacks and zero-width steganography (see Misc).
- Mojibake: text decoded with the wrong codec (`Ã©` = UTF-8 read as Latin-1) → `s.encode('latin-1').decode('utf-8')`.

## Quick reference

| Clue / situation | First action |
|---|---|
| `70 76 65 71` | Decimal ASCII |
| `\u006e` | unicode_escape |
| Wide letters | NFKC |
