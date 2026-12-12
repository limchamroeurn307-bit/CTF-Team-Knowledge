# Caesar / ROT cipher

> **Category:** Cryptography · Classical · **Difficulty:** Beginner · **Owner:** P2 · **Lab demo:** `solves/s01_caesar.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Vigenère cipher](../vigenere-cipher/README.md) · [Frequency analysis and cipher identification](../frequency-analysis/README.md) · [Affine cipher](../affine-cipher/README.md)
> **Practice first:** exercise C01 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Every letter is shifted by the same amount *k* (ROT13 is *k*=13). Only 25 useful keys exist.
- **Objective:** Recover the shift and read the plaintext.
- **Concepts:** Modular arithmetic on letters (A=0 … Z=25), brute force, scoring text as English.
- **Typical difficulty:** Beginner; only harder when combined with another layer.

## Recognition

- Only letters change; spaces, punctuation and word lengths are kept (`Uryyb, jbeyq!`).
- A word of the form `XXXX{...}` where the 4 letters are not `FLAG` but the braces are kept: shift `X→F`.
- Letter frequencies look like English but **shifted** (the most common letter is not E).
- Distinguish: Vigenère keeps word lengths too but frequencies are flat (IC ≈ 0.04); substitution has English IC but no single shift fits.

## Prerequisites

- Letter ↔ number mapping and `(x + k) mod 26`.
- Chi-squared against English letter frequencies: lower = more English-like.
- Case and non-letters are usually left unchanged.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| CyberChef | Quick manual decoding, chaining operations | Recipe: *From Base64 → ROT13 →* … |
| dCode.fr | Cipher identifier + solvers for classical ciphers | Paste text into *Cipher Identifier* |
| Python | Brute-force all 25 shifts and score | `''.join(chr((ord(c)-65-k)%26+65) ...)` |
| `tr` | ROT13 in one line | `tr 'A-Za-z' 'N-ZA-Mn-za-m' < c.txt` |

### Scripts and automation

- `challenges/shared/scripts/encoding_detector.py <file>` (auto-detects and peels base64/hex/binary/rot layers)
- Lab helper `lablib.py` (chi-squared, index of coincidence, quadgram score): copy it when you need English scoring

## Solving workflow

1. Look at the text: letters only shifted? Known prefix visible (`SYNT{` = ROT13 of `FLAG{`)?
2. If a known prefix exists, compute `k = (cipher_letter − plain_letter) mod 26` from one letter and confirm with the others.
3. Otherwise decrypt with all 25 shifts and rank by chi-squared (or just read the 25 lines for short texts).
4. Check the best candidate reads as English; extract the flag (keep the case the challenge uses).

**If that fails:**
- No shift reads well → it is probably not Caesar: measure the IC ([Frequency analysis](../frequency-analysis/README.md)).
- Digits also rotated → try ROT47 (printable ASCII 33–126) or a ROT on 0-9.

## Worked example (verified in the local lab)

A paragraph of English with an embedded flag, shifted by an unknown key. The solve ranks all 25 shifts by chi-squared.

Challenge files (`public/01/`): `ciphertext.txt`

<!-- BEGIN demo-code s01 -->
_File: `challenges/cryptography/scripts/lab/solves/s01_caesar.py`_

```python
"""01 Caesar: try all 25 shifts, rank by English letter statistics (chi-squared)."""
from common import pub, step, show, find_flag, done
from lablib import chi_squared

ct = pub("01", "ciphertext.txt").strip()
show("ciphertext", ct)


def shift(s, k):
    return "".join(chr((ord(c) - b + k) % 26 + b) if c.isalpha() else c
                   for c in s for b in [65 if c.isupper() else 97])


step("Brute-force all shifts; lowest chi-squared = most English-like")
ranked = sorted((chi_squared(shift(ct, -k)), k) for k in range(26))
for score, k in ranked[:3]:
    print(f"    shift {k:2d}  chi2={score:7.1f}  {shift(ct, -k)}")
best = shift(ct, -ranked[0][1])
done(find_flag(best))
```
<!-- END demo-code s01 -->

Output of the verified run:

<!-- BEGIN demo-output s01 -->
```text
$ python3 solves/s01_caesar.py
ciphertext: Lzw xdsy ak XDSY{jglslw_sfv_jwsv}
[*] Brute-force all shifts; lowest chi-squared = most English-like
    shift 18  chi2=   19.7  The flag is FLAG{rotate_and_read}
    shift  3  chi2=   96.0  Iwt uapv xh UAPV{gdipit_pcs_gtps}
    shift 11  chi2=  104.3  Aol mshn pz MSHN{yvahal_huk_ylhk}
[+] FLAG: FLAG{rotate_and_read}
```
<!-- END demo-output s01 -->

**Why it works:** the true shift produces letter counts closest to English, so its chi-squared score is lowest by a wide margin.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s01 -->
_File: `challenges/cryptography/scripts/lab/solves/s01_caesar.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 01 Caesar on Kali: brute-force all 25 shifts with tr, keep the line that contains the flag format.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/01
a=abcdefghijklmnopqrstuvwxyz
echo "[*] ciphertext: $(cat $P/ciphertext.txt)"
for k in $(seq 1 25); do
  to="${a:k}${a:0:k}"                                  # shift every letter by k
  echo "shift $k: $(tr "$a${a^^}" "$to${to^^}" < $P/ciphertext.txt)"
done | tee /tmp/c01.txt | grep 'FLAG{'
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' /tmp/c01.txt | head -1)"
```
<!-- END demo-kali s01 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s01 -->
```text
$ bash solves/s01_caesar.sh
[*] ciphertext: Lzw xdsy ak XDSY{jglslw_sfv_jwsv}
shift 8: The flag is FLAG{rotate_and_read}
[+] FLAG: FLAG{rotate_and_read}
```
<!-- END demo-kali-output s01 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Shifting in the wrong direction (encrypt vs decrypt): check one known letter.
- Applying the shift to digits and braces.
- Trusting chi-squared on a 10-letter string: read all 25 candidates instead.

### Advanced techniques and variations

- ROT47 covers all printable ASCII; ROT-N with a custom alphabet (`A-Za-z0-9`).
- Caesar as one layer of a chain: decode outer layers first.
- Keyed Caesar (shifted mixed alphabet) behaves like [substitution](../substitution-cipher/README.md).

## Quick reference

| Clue / situation | First action |
|---|---|
| `SYNT{...}` | ROT13 |
| Word lengths kept, English IC, shifted frequencies | Brute force 25 shifts + chi-squared |
| Digits/symbols also scrambled | ROT47 |
