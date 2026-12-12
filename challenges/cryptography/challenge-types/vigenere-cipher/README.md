# Vigenère cipher

> **Category:** Cryptography · Classical · **Difficulty:** Beginner → Intermediate · **Owner:** P2 · **Lab demo:** `solves/s02_vigenere.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Caesar / ROT cipher](../caesar-cipher/README.md) · [Frequency analysis and cipher identification](../frequency-analysis/README.md) · [Repeating-key XOR](../repeating-key-xor/README.md)
> **Practice first:** exercise C02 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** A Caesar shift that changes with each letter, following a repeating keyword (key `LEMON`: shifts 11,4,12,14,13,11,…).
- **Objective:** Find the key length, then each key letter, then decrypt.
- **Concepts:** Periodicity, index of coincidence (IC), splitting into columns, Caesar per column.
- **Typical difficulty:** Beginner with tools; Intermediate when the text is short or the alphabet is unusual.

## Recognition

- Word lengths and punctuation kept, but letter frequencies are **flat** (IC ≈ 0.038–0.045 instead of English 0.066).
- Repeated trigrams at distances that share a factor (Kasiski).
- Challenge says *key*, *keyword*, *polyalphabetic*, *Le Chiffre indéchiffrable*.
- Distinguish: repeating-key XOR is the same idea on bytes (non-letters change too).

## Prerequisites

- Caesar cipher.
- IC = Σ n_i(n_i−1) / N(N−1); English ≈ 0.066, random ≈ 0.038.
- Splitting text into *L* columns: column *j* holds letters j, j+L, j+2L… (count only letters if non-letters don't consume key letters).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| dCode.fr | Cipher identifier + solvers for classical ciphers | Paste text into *Cipher Identifier* |
| Python | IC per key length, chi-squared per column | see the worked example |
| CyberChef | Quick manual decoding, chaining operations | Recipe: *From Base64 → ROT13 →* … |
| guballa.de Vigenère solver | Fast online solver for long texts | Paste ciphertext, *Break cipher* |

### Scripts and automation

- Lab helper `lablib.py` (chi-squared, index of coincidence, quadgram score): copy it when you need English scoring
- `challenges/shared/scripts/encoding_detector.py <file>` (auto-detects and peels base64/hex/binary/rot layers)

## Solving workflow

1. Strip non-letters (keep a map to restore them) and uppercase.
2. For key lengths 1–20: split into columns and compute the average IC; the true length (and its multiples) jump towards 0.066.
3. Take the smallest length with a high IC.
4. For each column, try 26 shifts and keep the one with the lowest chi-squared → key letter.
5. Decrypt, restore punctuation, read. If one or two key letters look wrong, fix them by hand (the plaintext shows where).

**If that fails:**
- Known plaintext (`FLAG{`): subtract it from the ciphertext to read part of the key directly.
- Key shows as a word with one odd letter: columns too short; try the next best shift for that column.
- Beaufort / variant Beaufort: same attack with `k − c` or `c + k`.

## Worked example (verified in the local lab)

Ciphertext from a long English text encrypted with an unknown keyword. The solve finds the period with the IC and solves each column as a Caesar.

Challenge files (`public/02/`): `ciphertext.txt`

<!-- BEGIN demo-code s02 -->
_File: `challenges/cryptography/scripts/lab/solves/s02_vigenere.py`_

```python
"""02 Vigenere: find the key length with the index of coincidence, then solve each column as a Caesar."""
from common import pub, step, show, find_flag, done
from lablib import letters, index_of_coincidence, chi_squared

ct = pub("02", "ciphertext.txt").strip()
L = letters(ct)
show("ciphertext", ct, 120)

step("Average IC of the columns for each candidate key length (English ~0.066, random ~0.038)")
scores = []
for n in range(1, 16):
    ic = sum(index_of_coincidence(L[i::n]) for i in range(n)) / n
    scores.append((ic, n))
    print(f"    len {n:2d}: IC={ic:.4f}")
keylen = next(n for ic, n in sorted(scores, key=lambda x: x[1]) if ic > 0.06)   # smallest length that looks English
show("key length", keylen)

step("Each column is a Caesar cipher: pick the shift with the lowest chi-squared")
key = ""
for i in range(keylen):
    col = L[i::keylen]
    best = min(range(26), key=lambda k: chi_squared("".join(chr((ord(c) - 97 - k) % 26 + 97) for c in col)))
    key += chr(best + 97)
show("key", key)

out, j = [], 0
for c in ct:
    if c.isalpha():
        b = 65 if c.isupper() else 97
        out.append(chr((ord(c) - b - (ord(key[j % keylen]) - 97)) % 26 + b))
        j += 1
    else:
        out.append(c)
pt = "".join(out)
show("plaintext (end)", pt[-80:])
done(find_flag(pt))
```
<!-- END demo-code s02 -->

Output of the verified run:

<!-- BEGIN demo-output s02 -->
```text
$ python3 solves/s02_vigenere.py
ciphertext: Pvrkc krlm gaek cwall grceuex xyr qlnz pvncnf mlv flmr eijfzn fhserc oe eekrc. Tux jrfeefm wfygee bw ebe tux tvedoa plf  ...[truncated]
[*] Average IC of the columns for each candidate key length (English ~0.066, random ~0.038)
    len  1: IC=0.0424
    len  2: IC=0.0418
    len  3: IC=0.0430
    len  4: IC=0.0427
    len  5: IC=0.0442
    len  6: IC=0.0433
    len  7: IC=0.0654
    len  8: IC=0.0425
    len  9: IC=0.0401
    len 10: IC=0.0421
    len 11: IC=0.0426
    len 12: IC=0.0444
    len 13: IC=0.0417
    len 14: IC=0.0625
    len 15: IC=0.0450
    key length: 7
[*] Each column is a Caesar cipher: pick the shift with the lowest chi-squared
    key: lantern
    plaintext (end): ion and you will waste far less time. The flag is FLAG{kasiski_found_the_period}
[+] FLAG: FLAG{kasiski_found_the_period}
```
<!-- END demo-output s02 -->

**Why it works:** each column was shifted by one key letter, so each column alone is a Caesar cipher with English statistics.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s02 -->
_File: `challenges/cryptography/scripts/lab/solves/s02_vigenere.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 02 Vigenère on Kali: no stock CLI breaks it, so use the team script (period by IC, key by chi-squared).
# Online alternative: dcode.fr/vigenere-cipher or guballa.de/vigenere-solver.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/02
S=../../classic_solver.py                       # challenges/cryptography/scripts/classic_solver.py
python3 $S analyze $P/ciphertext.txt
python3 $S vigenere $P/ciphertext.txt | grep -E 'key length .*<-|^key' 
OUT=$(python3 $S vigenere $P/ciphertext.txt)
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' <<<"$OUT" | head -1)"
```
<!-- END demo-kali s02 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s02 -->
```text
$ bash solves/s02_vigenere.sh
letters: 505   IC: 0.0424 (English 0.066, random 0.038)   top letters: RELNGXFY
guess: flat frequencies -> polyalphabetic: try `vigenere` (or not a classical cipher)
  key length  7: avg IC 0.0654  <-
  key length 14: avg IC 0.0625  <-
key length 7, key: LANTERN
[+] FLAG: FLAG{kasiski_found_the_period}
```
<!-- END demo-kali-output s02 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Counting spaces/punctuation when the cipher skipped them (columns become misaligned).
- Choosing a multiple of the real key length (still works but each column is shorter, so noisier).
- Short ciphertext (< 10× key length): statistics fail; use known plaintext.

### Advanced techniques and variations

- Autokey Vigenère (key extended by the plaintext): attack with known plaintext or crib dragging.
- Running-key cipher (key is a book passage): crib-drag common words.
- Gronsfeld = Vigenère with digit keys.

## Quick reference

| Clue / situation | First action |
|---|---|
| Flat frequencies, word lengths kept | IC per key length |
| Known `FLAG{` prefix | Subtract → key letters |
| Bytes, not letters | [Repeating-key XOR](../repeating-key-xor/README.md) |
