# Encoding chains (data transformation)

> **Category:** Misc · Data · **Difficulty:** Beginner → Intermediate · **Owner:** all · **Lab demo:** `solves/s01_encoding_chain.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Unicode tricks and zero-width steganography](../unicode-steganography/README.md)
> **Practice first:** exercise M01 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Data wrapped in several encodings/compressions/simple transforms (base32 → hex → reversed → base85 → zlib → ROT13…).
- **Objective:** Identify each layer, undo it, repeat until the flag appears.
- **Concepts:** Alphabets of encodings, magic bytes of compressions, simple reversible transforms.
- **Typical difficulty:** Beginner to Intermediate (layers that hide their alphabet: reversal, XOR).

## Recognition

- A blob of text with no hint, often long.
- Alphabet clues: `A-Z2-7=` base32, `0-9a-f` hex, `A-Za-z0-9+/=` base64, lots of punctuation base85, `78 9c/da` zlib, `1f 8b` gzip, `BZh` bzip2.
- Something almost right (hex that decodes to junk, braces in the right place but letters wrong) → a simple transform (reverse, ROT, XOR) sits in between.

## Prerequisites

- Each layer's output must be valid input for the next: if a decode fails, the order or the layer is wrong.
- Compression shows up as binary starting with magic bytes.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| CyberChef | Build and test a decoding recipe; *Magic* suggests next steps | web app |
| Python | Script the chain so you can rerun it | see the worked example |
| file / xxd | Identify binary layers | `xxd blob \| head -2` |

### Scripts and automation

- `challenges/shared/scripts/encoding_detector.py <data>` (peels common layers automatically)
- `challenges/shared/scripts/flag_search.py <file>`

## Solving workflow

1. Look at the alphabet and length; guess the layer.
2. Decode; look at the result (printable? magic bytes?).
3. If a layer gives junk, try the cheap transforms first: reverse, ROT13, swap case, XOR with one byte.
4. Repeat; record each step (the writeup needs the chain).

## Worked example (verified in the local lab)

`message.txt` is base32. Underneath: reversed hex, base85, zlib and ROT13.

Challenge files (`public/01/`): `message.txt`

<!-- BEGIN demo-code s01 -->
_File: `challenges/misc/scripts/lab/solves/s01_encoding_chain.py`_

```python
"""01 Encoding chains: identify each layer by its alphabet/magic, decode, repeat until readable."""
import base64
import codecs
import zlib
from common import pub, step, show, done, find_flag

data = pub("01", "message.txt").read_bytes().strip()
show("start", data[:60])
step("Layer 1: only A-Z2-7 and '=' -> base32")
data = base64.b32decode(data)
show("after base32", data[:60])
step("Layer 2: only hex digits, but decoding gives junk; reversed it starts with a sensible byte -> reverse, then hex")
data = bytes.fromhex(data.decode()[::-1])
show("after reverse+hex", data[:60])
step("Layer 3: many punctuation characters -> base85")
data = base64.b85decode(data)
show("after base85 (first bytes)", data[:12].hex())
step("Layer 4: starts with 78 da -> zlib")
data = zlib.decompress(data)
show("after zlib", data)
step("Layer 5: braces in place, letters shifted by 13 -> ROT13")
text = codecs.decode(data.decode(), "rot13")
show("result", text)
done(find_flag(text))
```
<!-- END demo-code s01 -->

Output of the verified run:

<!-- BEGIN demo-output s01 -->
```text
$ python3 solves/s01_encoding_chain.py
start: b'GMZWENZTGM3DMNZTGY3TANZRGM2TGZRWMM2DENJWGQ3TOMJSGMZDSNDCGZRD'
[*] Layer 1: only A-Z2-7 and '=' -> base32
    after base32: b'33b733667367071353f6c4256477123294b6b34412b7e435645776570664'
[*] Layer 2: only hex digits, but decoding gives junk; reversed it starts with a sensible byte -> reverse, then hex
    after reverse+hex: b'c-jk&^b4s@E-I>wPf9F`uguFSN{!D;kI#!wFRLo51pv7f3{3'
[*] Layer 3: many punctuation characters -> base85
    after base85 (first bytes): 78da0b8ef40ba94e2e2aaa8c
[*] Layer 4: starts with 78 da -> zlib
    after zlib: b'SYNT{crry_bar_ynlre_ng_n_gvzr}'
[*] Layer 5: braces in place, letters shifted by 13 -> ROT13
    result: FLAG{peel_one_layer_at_a_time}
[+] FLAG: FLAG{peel_one_layer_at_a_time}
```
<!-- END demo-output s01 -->

**Why it works:** hex decoding failed until the string was reversed (it began with a valid byte only when read backwards); zlib was recognised by its `78 da` header.

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Decoding hex that is actually reversed or nibble-swapped.
- Treating base85 variants as one (Ascii85 `<~ ~>`, Z85, RFC1924).
- Losing track of the order.

### Advanced techniques and variations

- Encodings chosen at random per layer: write a loop that tries each decoder and keeps the plausible ones.
- Custom alphabets: see crypto *custom encoding*.

## Quick reference

| Clue / situation | First action |
|---|---|
| `A-Z2-7=` | base32 |
| Hex → junk | Reverse first |
| `78 9c`/`78 da` | zlib |
