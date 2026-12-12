# Affine cipher

> **Category:** Cryptography · Classical · **Difficulty:** Beginner · **Owner:** P2 · **Lab demo:** `solves/s03_affine.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Caesar / ROT cipher](../caesar-cipher/README.md) · [Monoalphabetic substitution](../substitution-cipher/README.md)
> **Practice first:** exercise C03 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** E(x) = (a·x + b) mod 26, with gcd(a, 26) = 1. Only 12 × 26 = 312 keys.
- **Objective:** Recover a and b (or just try all 312) and invert: D(y) = a⁻¹·(y − b) mod 26.
- **Concepts:** Modular inverse, solving two linear equations mod 26.
- **Typical difficulty:** Beginner.

## Recognition

- Challenge says *affine*, or gives the formula.
- Looks like a substitution cipher but the mapping is linear: if A→I and B→N then C→S (constant step).
- Caesar fails but frequency pattern is English (IC ≈ 0.066).

## Prerequisites

- Modular inverse: a·a⁻¹ ≡ 1 (mod 26); valid a ∈ {1,3,5,7,9,11,15,17,19,21,23,25}.
- Two known plaintext letters give two equations; subtract them to get a·(x1−x2) ≡ y1−y2.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| dCode.fr | Cipher identifier + solvers for classical ciphers | Paste text into *Cipher Identifier* |
| Python `pow(a, -1, 26)` | Modular inverse (Python 3.8+) | `pow(5, -1, 26)` → 21 |
| CyberChef | Quick manual decoding, chaining operations | Recipe: *From Base64 → ROT13 →* … |

### Scripts and automation

- Lab helper `lablib.py` (chi-squared, index of coincidence, quadgram score): copy it when you need English scoring

## Solving workflow

1. Use the known prefix `FLAG` (4 letters → plenty of equations).
2. Pick two letters whose difference is invertible mod 26 and solve for a, then b = y − a·x.
3. Check a is valid (gcd(a,26)=1) and that the other known letters agree.
4. Decrypt everything with D(y) = a⁻¹(y − b). No known text? Brute-force all 312 keys and score as English.

**If that fails:**
- Difference not invertible (even or 13): choose another letter pair.
- Affine over 256 (bytes): same algebra mod 256, a must be odd.

## Worked example (verified in the local lab)

An affine-encrypted message whose flag starts with `FLAG`. The solve picks an invertible pair of letters from `FLAG` and solves for a and b.

Challenge files (`public/03/`): `README.txt`, `ciphertext.txt`

<!-- BEGIN demo-code s03 -->
_File: `challenges/cryptography/scripts/lab/solves/s03_affine.py`_

```python
"""03 Affine: the known prefix 'FLAG' gives linear equations mod 26 -> solve for a and b."""
from itertools import combinations
from math import gcd
from common import pub, step, show, find_flag, done

ct = pub("03", "ciphertext.txt").strip()
show("ciphertext", ct)
idx = lambda c: ord(c.upper()) - 65

step("Known plaintext 'FLAG' lines up with the first 4 ciphertext letters. E(x) = a*x + b (mod 26)")
pairs = [(idx(p), idx(c)) for p, c in zip("FLAG", ct[:4])]
show("(plain, cipher) pairs", pairs)
step("Subtracting two equations: (x1-x2)*a = y1-y2 (mod 26). Need gcd(x1-x2, 26) = 1 to divide")
for (x1, y1), (x2, y2) in combinations(pairs, 2):
    dx, dy = (x1 - x2) % 26, (y1 - y2) % 26
    print(f"    x1-x2 = {dx:2d}  gcd(.,26) = {gcd(dx, 26)}", "<- usable" if gcd(dx, 26) == 1 else "(not invertible)")
    if gcd(dx, 26) == 1:
        a = dy * pow(dx, -1, 26) % 26
        b = (y1 - a * x1) % 26
        break
show("a, b", (a, b))
ainv = pow(a, -1, 26)
pt = "".join(chr((ainv * (idx(c) - b)) % 26 + (65 if c.isupper() else 97)) if c.isalpha() else c for c in ct)
show("decrypted", pt)
done(find_flag(pt))
```
<!-- END demo-code s03 -->

Output of the verified run:

<!-- BEGIN demo-output s03 -->
```text
$ python3 solves/s03_affine.py
ciphertext: PNIG{tsm_nyttylc_poj_txy_novy}
[*] Known plaintext 'FLAG' lines up with the first 4 ciphertext letters. E(x) = a*x + b (mod 26)
    (plain, cipher) pairs: [(5, 15), (11, 13), (0, 8), (6, 6)]
[*] Subtracting two equations: (x1-x2)*a = y1-y2 (mod 26). Need gcd(x1-x2, 26) = 1 to divide
    x1-x2 = 20  gcd(.,26) = 2 (not invertible)
    x1-x2 =  5  gcd(.,26) = 1 <- usable
    a, b: (17, 8)
    decrypted: FLAG{two_letters_fix_the_line}
[+] FLAG: FLAG{two_letters_fix_the_line}
```
<!-- END demo-output s03 -->

**Why it works:** the first attempt (F, L) fails because the difference is not invertible mod 26; the solve then tries the next pair automatically.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s03 -->
_File: `challenges/cryptography/scripts/lab/solves/s03_affine.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 03 Affine on Kali: build the substitution alphabet for each of the 312 keys and decrypt with tr.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/03
a=abcdefghijklmnopqrstuvwxyz
for A in 1 3 5 7 9 11 15 17 19 21 23 25; do
  for B in $(seq 0 25); do
    enc=""
    for x in $(seq 0 25); do enc+=${a:$(( (A*x+B) % 26 )):1}; done    # plaintext letter x -> cipher letter
    pt=$(tr "$enc${enc^^}" "$a${a^^}" < $P/ciphertext.txt)
    if grep -q 'FLAG{' <<<"$pt"; then echo "a=$A b=$B -> $pt"; fi
  done
done | tee /tmp/c03.txt | cut -c1-120
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' /tmp/c03.txt | head -1)"
```
<!-- END demo-kali s03 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s03 -->
```text
$ bash solves/s03_affine.sh
a=17 b=8 -> FLAG{two_letters_fix_the_line}
[+] FLAG: FLAG{two_letters_fix_the_line}
```
<!-- END demo-kali-output s03 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Dividing normally instead of multiplying by the modular inverse.
- Using a letter pair whose difference shares a factor with 26.
- Forgetting that the challenge may use a 0- or 1-based alphabet.

### Advanced techniques and variations

- Affine on bytes or on a custom alphabet (mod len(alphabet)).
- Hill cipher is the matrix generalisation (solve with known plaintext and a matrix inverse mod 26).

## Quick reference

| Clue / situation | First action |
|---|---|
| Formula `ax+b` | Solve with two known letters |
| No known text | Brute force 312 keys + English score |
