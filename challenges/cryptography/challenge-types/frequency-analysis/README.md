# Frequency analysis and cipher identification

> **Category:** Cryptography · Classical · **Difficulty:** Beginner → Intermediate · **Owner:** P2 · **Lab demo:** `solves/s06_frequency.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Caesar / ROT cipher](../caesar-cipher/README.md) · [Vigenère cipher](../vigenere-cipher/README.md) · [Monoalphabetic substitution](../substitution-cipher/README.md) · [Transposition (columnar)](../transposition-cipher/README.md)
> **Practice first:** exercise C06 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Using letter statistics to tell **which** classical cipher you face, and to break it.
- **Objective:** Classify an unknown ciphertext quickly, then apply the right attack.
- **Concepts:** Letter frequency, index of coincidence (IC), chi-squared.
- **Typical difficulty:** Beginner; the skill is in reading the numbers.

## Recognition

- Several unknown ciphertexts, or one ciphertext with no hint about the cipher.
- Classification table:
- • English letter order + readable shape → transposition. • English IC (≈0.066), frequencies shifted → Caesar/affine/substitution.
- • Flat (IC ≈ 0.038–0.045) → polyalphabetic (Vigenère) or modern cipher/random.

## Prerequisites

- IC formula and the two reference values (0.066 English, 0.038 random).
- Chi-squared vs English frequencies.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| dCode.fr | Cipher identifier + solvers for classical ciphers | Paste text into *Cipher Identifier* |
| Python `collections.Counter` | Counts, IC, top letters | `Counter(c for c in t if c.isalpha()).most_common()` |

### Scripts and automation

- Lab helper `lablib.py` (chi-squared, index of coincidence, quadgram score): copy it when you need English scoring
- `challenges/shared/scripts/strings_analyzer.py` for character-class statistics of unknown blobs

## Solving workflow

1. Count letters; compute IC.
2. IC ≈ 0.066: check whether the top letters are E,T,A (transposition) or shifted (Caesar) or scrambled (substitution).
3. IC low: test periods for Vigenère; if no period works, it is probably not a classical cipher.
4. Apply the matching attack; read the flag.

## Worked example (verified in the local lab)

Three intercepted messages encrypted with three different ciphers; the README gives the second half of the flag. The solve classifies each message by IC and letter order, then breaks the Caesar one.

Challenge files (`public/06/`): `README.txt`, `mystery_A.txt`, `mystery_B.txt`, `mystery_C.txt`

<!-- BEGIN demo-code s06 -->
_File: `challenges/cryptography/scripts/lab/solves/s06_frequency.py`_

```python
"""06 Frequency analysis: classify unknown ciphertexts by statistics, then break the right one."""
from collections import Counter
from common import pub, step, show, find_flag, done
from lablib import index_of_coincidence, chi_squared, letters

step("For each message: index of coincidence (IC) and the most common letters")
info = {}
for name in "ABC":
    t = pub("06", f"mystery_{name}.txt")
    ic = index_of_coincidence(t)
    top = "".join(c for c, _ in Counter(letters(t)).most_common(6))
    info[name] = (t, ic, top)
    print(f"    {name}: IC={ic:.4f}  top letters={top}  chi2 vs English={chi_squared(t):8.1f}")
step("Interpretation: IC ~0.066 = monoalphabetic or transposition; ~0.04 = polyalphabetic")
step("High IC + English letters on top (e,t,a,o...) = transposition (letters unchanged, order changed)")
step("High IC + shifted letters on top = substitution/Caesar  -> the Caesar one is the one to shift")
caesar = min((n for n in "ABC" if info[n][1] > 0.06), key=lambda n: -chi_squared(info[n][0]))
show("Caesar-like message", caesar)
t = info[caesar][0]
top = info[caesar][2][0]
k = (ord(top) - ord("e")) % 26
show("most common letter -> 'e' gives shift", k)


def unshift(s, k):
    return "".join(chr((ord(c) - b - k) % 26 + b) if c.isalpha() else c for c in s for b in [65 if c.isupper() else 97])


pt = unshift(t, k)
show("decrypted (end)", pt[-60:])
part1 = pt[pt.index("FLAG{"):].strip()
rest = pub("06", "README.txt").split("flag is: ")[1].strip()
show("flag part 1 + README part", (part1, rest))
done(find_flag(part1 + rest))
```
<!-- END demo-code s06 -->

Output of the verified run:

<!-- BEGIN demo-output s06 -->
```text
$ python3 solves/s06_frequency.py
[*] For each message: index of coincidence (IC) and the most common letters
    A: IC=0.0416  top letters=xrkuin  chi2 vs English=  2533.9
    B: IC=0.0733  top letters=peldzc  chi2 vs English=  3562.3
    C: IC=0.0753  top letters=etsaor  chi2 vs English=    34.2
[*] Interpretation: IC ~0.066 = monoalphabetic or transposition; ~0.04 = polyalphabetic
[*] High IC + English letters on top (e,t,a,o...) = transposition (letters unchanged, order changed)
[*] High IC + shifted letters on top = substitution/Caesar  -> the Caesar one is the one to shift
    Caesar-like message: B
    most common letter -> 'e' gives shift: 11
    decrypted (end): ten than others, and that the flag part one is FLAG{index_o
    flag part 1 + README part: ('FLAG{index_o', 'f_coincidence_tells_all}')
[+] FLAG: FLAG{index_of_coincidence_tells_all}
```
<!-- END demo-output s06 -->

**Why it works:** IC separates monoalphabetic from polyalphabetic ciphers, and whether E/T/A stay on top separates transposition from substitution.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s06 -->
_File: `challenges/cryptography/scripts/lab/solves/s06_frequency_analysis.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 06 Frequency analysis on Kali: index of coincidence with awk, then break the Caesar one with tr.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/06
for f in $P/mystery_*.txt; do
  tr -cd 'a-zA-Z' < "$f" | tr 'A-Z' 'a-z' | fold -w1 | sort | uniq -c | \
    awk -v f="$(basename "$f")" '{n+=$1; s+=$1*($1-1); top=top (NR<=4?$2:"")} END{printf "%s IC=%.4f top=%s\n", f, s/(n*(n-1)), top}' \
    < <(tr -cd 'a-zA-Z' < "$f" | tr 'A-Z' 'a-z' | fold -w1 | sort | uniq -c | sort -rn)
done
echo "[*] B: English IC (~0.066) but shifted top letters -> Caesar. A: flat (Vigenère). C: English top letters (transposition)."
a=abcdefghijklmnopqrstuvwxyz
for k in $(seq 1 25); do to="${a:k}${a:0:k}"; tr "$a${a^^}" "$to${to^^}" < $P/mystery_B.txt; done | grep -o 'FLAG{[a-z_]*' | head -1 | tee /tmp/c06.txt
first=$(cat /tmp/c06.txt); rest=$(grep -o 'rest of the flag is: .*' $P/README.txt | cut -d' ' -f6)
echo "[+] FLAG: ${first}${rest}"
```
<!-- END demo-kali s06 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s06 -->
```text
$ bash solves/s06_frequency_analysis.sh
mystery_A.txt IC=0.0416 top=xrku
mystery_B.txt IC=0.0733 top=peld
mystery_C.txt IC=0.0753 top=etsa
[*] B: English IC (~0.066) but shifted top letters -> Caesar. A: flat (Vigenère). C: English top letters (transposition).
FLAG{index_o
[+] FLAG: FLAG{index_of_coincidence_tells_all}
```
<!-- END demo-kali-output s06 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Computing IC over spaces and punctuation.
- Trusting statistics on fewer than ~100 letters.
- Forgetting non-English plaintext (frequencies differ).

### Advanced techniques and variations

- Bigram/trigram statistics; Kasiski examination; NCA-style classifiers (dCode cipher identifier).
- Other languages: build your own frequency table from a corpus.

## Quick reference

| Clue / situation | First action |
|---|---|
| Unknown classical text | IC + top letters |
| IC ≈ 0.066 + ETAOIN on top | Transposition |
| IC ≈ 0.04 | Vigenère period test |
