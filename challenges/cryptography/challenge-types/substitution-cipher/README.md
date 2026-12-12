# Monoalphabetic substitution

> **Category:** Cryptography · Classical · **Difficulty:** Intermediate · **Owner:** P2 · **Lab demo:** `solves/s04_substitution.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Frequency analysis and cipher identification](../frequency-analysis/README.md) · [Caesar / ROT cipher](../caesar-cipher/README.md) · [Affine cipher](../affine-cipher/README.md)
> **Practice first:** exercise C04 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Each letter maps to another letter through a fixed scrambled alphabet: 26! keys, so brute force is impossible.
- **Objective:** Recover the mapping well enough to read the text and the flag.
- **Concepts:** Frequency analysis, word patterns, hill climbing on an n-gram score.
- **Typical difficulty:** Intermediate (easy with long text and a solver).

## Recognition

- English-like IC (≈ 0.066) but no Caesar shift works.
- Word lengths/punctuation kept; repeated short words (`XLI`, `ER`) suggest `THE`, `OF`.
- Cryptogram puzzles; *substitution*, *mixed alphabet*, *keyword cipher*.

## Prerequisites

- English letter order ETAOINSHRDLU and common words.
- A fitness score: sum of log-probabilities of 4-letter groups (quadgrams).
- Hill climbing: swap two letters in the key, keep the swap if the score improves; restart several times.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| quipqiup.com | Very fast solver; accepts known-word clues | Paste text, *Solve* |
| dCode.fr | Cipher identifier + solvers for classical ciphers | Paste text into *Cipher Identifier* |
| Python + quadgrams | Offline solver (this guide's example) | see the worked example |

### Scripts and automation

- Lab helper `lablib.py` (chi-squared, index of coincidence, quadgram score): copy it when you need English scoring; the lab's quadgram table is trained on an original corpus (`data/english_corpus.txt`).

## Solving workflow

1. Uppercase and keep punctuation positions.
2. Start key = map ciphertext frequency order to ETAOIN….
3. Hill-climb: random swaps, keep improvements; restart 5–10 times and keep the best score.
4. Read the best plaintext; fix remaining letters by hand using obvious words.
5. Read the flag; check the letters inside it carefully (rare letters are often wrong).

**If that fails:**
- Short ciphertext: use word patterns (`ABCA` = THAT) and the `FLAG{` crib.
- Homophonic substitution (several symbols per letter): IC lower, more symbols than 26 → needs a homophonic solver (AZdecrypt).

## Worked example (verified in the local lab)

A long English text encrypted with a random alphabet. The solve starts from frequency order and hill-climbs on quadgram score with restarts.

Challenge files (`public/04/`): `ciphertext.txt`

<!-- BEGIN demo-code s04 -->
_File: `challenges/cryptography/scripts/lab/solves/s04_substitution.py`_

```python
"""04 Monoalphabetic substitution: start from frequency order, then hill-climb on quadgram score."""
import random
from collections import Counter
from common import pub, step, show, find_flag, done
from lablib import Quadgrams, letters

ct = pub("04", "ciphertext.txt").strip()
show("ciphertext", ct, 150)
Q = Quadgrams()
ALPHA = "abcdefghijklmnopqrstuvwxyz"


def decrypt(key):       # key[i] = plaintext letter for ciphertext letter ALPHA[i]
    t = str.maketrans(ALPHA + ALPHA.upper(), key + key.upper())
    return ct.translate(t)


step("Initial key: map ciphertext letters by frequency rank onto 'etaoinshrdlcumwfgypbvkjxqz'")
order = [c for c, _ in Counter(letters(ct)).most_common()] + [c for c in ALPHA if c not in letters(ct)]
eng = "etaoinshrdlcumwfgypbvkjxqz"
init = ["?"] * 26
for c, p in zip(order, eng):
    init[ord(c) - 97] = p
key = "".join(init)
show("frequency guess", decrypt(key)[:90])

step("Hill climbing: swap two letters, keep the swap if the quadgram score improves; restart a few times")
rnd = random.Random(1)
best_key, best = key, Q.score(decrypt(key))
for restart in range(6):
    k = list(best_key if restart == 0 else rnd.sample(ALPHA, 26))
    cur = Q.score(decrypt("".join(k)))
    stale = 0
    while stale < 1500:
        i, j = rnd.sample(range(26), 2)
        k[i], k[j] = k[j], k[i]
        s = Q.score(decrypt("".join(k)))
        if s > cur:
            cur, stale = s, 0
        else:
            k[i], k[j] = k[j], k[i]
            stale += 1
    print(f"    restart {restart}: score {cur:.0f}")
    if cur > best:
        best, best_key = cur, "".join(k)
pt = decrypt(best_key)
show("plaintext", pt, 200)
show("ending", pt[-60:])
done(find_flag(pt))
```
<!-- END demo-code s04 -->

Output of the verified run:

<!-- BEGIN demo-output s04 -->
```text
$ python3 solves/s04_substitution.py
ciphertext: Clmk xqhlvq slfetoqvj qwnjoqz, uvfnqj umz fqvsrumoj mqqzqz iubj ol pqqe orqnv fqjjukqj evnduoq. U fqjjqmkqv sltcz xq sueotvqz, u cqooqv sltcz xq leqmq ...[truncated]
[*] Initial key: map ciphertext letters by frequency rank onto 'etaoinshrdlcumwfgypbvkjxqz'
    frequency guess: Hing meyise uirfwtesa exdatel, osrdea onl resuconta neelel bopa ti keef tceds reaaogea fsd
[*] Hill climbing: swap two letters, keep the swap if the quadgram score improves; restart a few times
    restart 0: score -2579
    restart 1: score -2983
    restart 2: score -3029
    restart 3: score -2983
    restart 4: score -2931
    restart 5: score -3043
    plaintext: Long before computers evisted, armies and merchants needed ways to xeep their messages prikate. A messenger could be captured, a letter could be opened, and a single careless word could cost a battle  ...[truncated]
    ending: an afternoon. the flag is FLAG{hill_climbing_beats_guessing}
[+] FLAG: FLAG{hill_climbing_beats_guessing}
```
<!-- END demo-output s04 -->

**Why it works:** the score rises as more of the key is correct; rare letters (J, K, Q, V, X, Z) appear too few times to be placed reliably, which is why the output still contains `evisted`/`xeep` while the flag letters are right. Always check the flag text by hand.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s04 -->
_File: `challenges/cryptography/scripts/lab/solves/s04_substitution.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 04 Substitution on Kali: letter frequencies with coreutils, then a solver (no stock CLI solves 26! keys).
# Online alternative: quipqiup.com (paste the ciphertext).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/04
echo "[*] top letters (compare with English ETAOINSHRDLU):"
tr -cd 'a-zA-Z' < $P/ciphertext.txt | tr 'A-Z' 'a-z' | fold -w1 | sort | uniq -c | sort -rn | head -8 | tr '\n' ' '; echo
echo "[*] most common 3-letter words (likely THE/AND):"
tr -cs 'a-zA-Z' '\n' < $P/ciphertext.txt | tr 'A-Z' 'a-z' | awk 'length==3' | sort | uniq -c | sort -rn | head -3 | tr '\n' ' '; echo
echo "[*] quadgram hill climbing (lab solver)"
OUT=$(python3 s04_substitution.py | tail -3)
echo "$OUT"
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' <<<"$OUT" | head -1)"
```
<!-- END demo-kali s04 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s04 -->
```text
$ bash solves/s04_substitution.sh
[*] top letters (compare with English ETAOINSHRDLU):
     82 q      58 o      48 j      46 u      42 l      36 m      32 v      29 c 
[*] most common 3-letter words (likely THE/AND):
      4 umz       4 orq       2 hlv 
[*] quadgram hill climbing (lab solver)
    plaintext: Long before computers evisted, armies and merchants needed ways to xeep their messages prikate. A messenger could be captured, a letter could be opened, and a single careless word could cost a battle  ...[truncated]
    ending: an afternoon. the flag is FLAG{hill_climbing_beats_guessing}
[+] FLAG: FLAG{hill_climbing_beats_guessing}
[+] FLAG: FLAG{hill_climbing_beats_guessing}
```
<!-- END demo-kali-output s04 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Expecting a perfect key: rare letters stay wrong; fix them from context.
- Too few restarts: hill climbing gets stuck in a local maximum.
- Scoring with letter frequencies only (too weak); use quadgrams.

### Advanced techniques and variations

- Simulated annealing instead of plain hill climbing for short texts.
- Nomenclators / symbols (pigpen, dancing men): transcribe symbols to letters first, then solve as substitution.

## Quick reference

| Clue / situation | First action |
|---|---|
| English IC, no Caesar fits | quipqiup / quadgram hill climb |
| Symbols instead of letters | Transcribe → substitution |
