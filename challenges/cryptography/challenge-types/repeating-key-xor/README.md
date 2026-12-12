# Repeating-key XOR

> **Category:** Cryptography · XOR · **Difficulty:** Intermediate · **Owner:** P2 · **Lab demo:** `solves/s14_repeating_xor.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Single-byte XOR](../single-byte-xor/README.md) · [Vigenère cipher](../vigenere-cipher/README.md) · [Known-plaintext attack (XOR with file headers)](../known-plaintext-attack/README.md)
> **Practice first:** exercise C14 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Vigenère on bytes: byte *i* is XORed with key[i mod L].
- **Objective:** Find the key length, then each key byte as a single-byte XOR.
- **Concepts:** Normalised Hamming distance, transposing into columns, scoring.
- **Typical difficulty:** Intermediate.

## Recognition

- XOR hint + multi-byte or unknown key.
- Single-byte XOR fails.
- Periodic patterns in the ciphertext.

## Prerequisites

- Hamming distance between two byte strings = number of differing bits.
- For the right key length, blocks XOR to plaintext⊕plaintext, which has fewer differing bits than random → lowest normalised distance.
- Column *j* (bytes j, j+L, …) is a single-byte XOR.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| xortool | Key length + key guess | `xortool -c 20 ct.bin` |
| CyberChef | Quick manual decoding, chaining operations | Recipe: *From Base64 → ROT13 →* … |
| Python | Hamming + column solve | see the worked example |

### Scripts and automation

- `challenges/shared/scripts/encoding_detector.py <file>` (auto-detects and peels base64/hex/binary/rot layers)
- Lab helper `lablib.py` (chi-squared, index of coincidence, quadgram score): copy it when you need English scoring

## Solving workflow

1. Decode container to bytes.
2. For key sizes 2–40: average normalised Hamming distance over many block pairs; keep the lowest few.
3. For each candidate size: solve each column as single-byte XOR; score the whole plaintext.
4. Prefer the **shortest** candidate whose score is close to the best (multiples of the true size also score well but have fewer bytes per column).
5. Read the key (often a word) and the plaintext.

**If that fails:**
- Known plaintext (flag prefix, file header) gives key bytes directly ([Known-plaintext attack](../known-plaintext-attack/README.md)).
- Short ciphertext: Hamming test is noisy; check each length's decryption by eye.

## Worked example (verified in the local lab)

Base64 ciphertext of English text XORed with an 8-letter key.

Challenge files (`public/14/`): `ciphertext.b64`

<!-- BEGIN demo-code s14 -->
_File: `challenges/cryptography/scripts/lab/solves/s14_repeating_xor.py`_

```python
"""14 Repeating-key XOR: guess the key size with normalised Hamming distance, then solve each
column as single-byte XOR."""
import base64
from common import pub, step, show, find_flag, done
from lablib import printable_score

ct = base64.b64decode(pub("14", "ciphertext.b64"))
show("ciphertext bytes", len(ct))


def hamming(a, b):
    return sum(bin(x ^ y).count("1") for x, y in zip(a, b))


step("Normalised Hamming distance averaged over up to 30 consecutive block pairs (lowest = likely keysize)")
scores = []
for ks in range(2, 41):
    blocks = [ct[i:i + ks] for i in range(0, len(ct) - ks + 1, ks)][:31]
    d = sum(hamming(blocks[i], blocks[i + 1]) for i in range(len(blocks) - 1)) / ((len(blocks) - 1) * ks)
    scores.append((d, ks))
scores.sort()
for d, ks in scores[:5]:
    print(f"    keysize {ks:2d}: {d:.3f}")

step("Solve each column as single-byte XOR for the top candidates")
cands = []
for _, ks in scores[:5]:
    key = bytes(max(range(256), key=lambda k: printable_score(bytes(b ^ k for b in ct[i::ks]))) for i in range(ks))
    pt = bytes(b ^ key[i % ks] for i, b in enumerate(ct))
    cands.append((printable_score(pt) / len(pt), ks, key))
    print(f"    keysize {ks:2d}: key={key!r} score/byte={cands[-1][0]:.2f}")
step("Multiples of the true size score almost as well (but have fewer bytes per column, so more errors).")
step("Pick the SHORTEST candidate scoring within 3% of the best: its columns have the most bytes, so fewest errors")
best = max(c[0] for c in cands)
key = min((c for c in cands if c[0] >= best * 0.97), key=lambda c: c[1])[2]
pt = bytes(b ^ key[i % len(key)] for i, b in enumerate(ct))
show("key", key)
show("plaintext end", pt[-60:])
done(find_flag(pt))
```
<!-- END demo-code s14 -->

Output of the verified run:

<!-- BEGIN demo-output s14 -->
```text
$ python3 solves/s14_repeating_xor.py
ciphertext bytes: 690
[*] Normalised Hamming distance averaged over up to 30 consecutive block pairs (lowest = likely keysize)
    keysize 16: 2.510
    keysize 32: 2.570
    keysize  8: 2.612
    keysize 24: 2.613
    keysize 40: 2.636
[*] Solve each column as single-byte XOR for the top candidates
    keysize 16: key=b'OBSIDIANOBSIDIAN' score/byte=1.81
    keysize 32: key=b'OBSIDIANOBSIDI@NOBSIDIANOBSIDIAN' score/byte=1.82
    keysize  8: key=b'OBSIDIAN' score/byte=1.81
    keysize 24: key=b'OBSIDIANOBSIDIANOBSIDIAN' score/byte=1.81
    keysize 40: key=b'OBSIDIANOBSIDI@NOBSIDI@NOBSIDIANOBSIDIAN' score/byte=1.81
[*] Multiples of the true size score almost as well (but have fewer bytes per column, so more errors).
[*] Pick the SHORTEST candidate scoring within 3% of the best: its columns have the most bytes, so fewest errors
    key: b'OBSIDIAN'
    plaintext end: b'afternoon.  The flag is FLAG{hamming_distance_finds_keysize}'
[+] FLAG: FLAG{hamming_distance_finds_keysize}
```
<!-- END demo-output s14 -->

**Why it works:** the first version of this solve picked the best-scoring candidate (a 24-byte multiple) and got two wrong letters. Choosing the shortest near-best size uses three times more bytes per column, so every key byte comes out right.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s14 -->
_File: `challenges/cryptography/scripts/lab/solves/s14_repeating_xor.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 14 Repeating-key XOR on Kali: xortool guesses the key length and key (assuming space is the most common byte),
# then you read the key, fix obvious damage by hand and decrypt with xortool-xor.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
base64 -d ../public/14/ciphertext.b64 > /tmp/c14.bin
cd /tmp && rm -rf xortool_out
xortool -c 20 c14.bin 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^ *8:|possible key|^[A-Za-z]'
echo "[*] xortool's key has two unprintable bytes (columns where space wasn't the top byte)."
echo "[*] Read it as a word: OBS?DI?N -> guess OBSIDIAN and verify by decrypting:"
xortool-xor -s OBSIDIAN -f c14.bin > c14.txt
head -c 160 c14.txt; echo " ..."
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' c14.txt | head -1)"
```
<!-- END demo-kali s14 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s14 -->
```text
$ bash solves/s14_repeating_xor.sh
The most probable key lengths:
 8:  16.1%
Key-length can be 4*n
1 possible key(s) of length 8:
OBS\x0cDI\x04N
Found 1 plaintexts with 95%+ valid characters
See files filename-key.csv, filename-char_used-perc_valid.csv
[*] xortool's key has two unprintable bytes (columns where space wasn't the top byte).
[*] Read it as a word: OBS?DI?N -> guess OBSIDIAN and verify by decrypting:
Long before computers existed, armies and merchants needed ways to keep their messages private. A messenger could be captured, a letter could be opened, and a s ...
[+] FLAG: FLAG{hamming_distance_finds_keysize}
```
<!-- END demo-kali-output s14 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Comparing only the first two blocks (too noisy): average many pairs.
- Picking a multiple of the key length; columns get shorter and errors appear (this lab's own first attempt).
- Forgetting the base64 layer.

### Advanced techniques and variations

- Key is a hash or random bytes: use known plaintext instead of English scoring.
- Many-time pad (same key stream for several messages): crib-drag.

## Quick reference

| Clue / situation | First action |
|---|---|
| XOR + longer key | Hamming distance → key size |
| Two key sizes close | Take the shorter one |
