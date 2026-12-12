# Transposition (columnar)

> **Category:** Cryptography · Classical · **Difficulty:** Intermediate · **Owner:** P2 · **Lab demo:** `solves/s05_transposition.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Monoalphabetic substitution](../substitution-cipher/README.md) · [Frequency analysis and cipher identification](../frequency-analysis/README.md)
> **Practice first:** exercise C05 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Letters stay the same but their **positions** are rearranged (columnar, rail fence, route ciphers).
- **Objective:** Find the arrangement (number of columns and column order) and restore the order.
- **Concepts:** Letter frequencies unchanged, permutations, scoring candidate orders.
- **Typical difficulty:** Beginner (rail fence) to Intermediate (keyed columnar).

## Recognition

- Letter frequencies are exactly English (E, T, A common) but the text is unreadable.
- `FLAG{` letters all present but scattered; braces in odd places.
- No word boundaries, or underscores instead of spaces.
- Distinguish: substitution changes letter identities, transposition doesn't.

## Prerequisites

- Columnar: write row by row into *n* columns, read column by column in key order.
- Rail fence: zig-zag over *r* rails.
- n! orders per width: brute force works for widths ≤ 8–9; larger needs hill climbing.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| dCode.fr | Cipher identifier + solvers for classical ciphers | Paste text into *Cipher Identifier* |
| CyberChef | Quick manual decoding, chaining operations | Recipe: *From Base64 → ROT13 →* … |
| Python `itertools.permutations` | Brute force widths and orders | see the worked example |

### Scripts and automation

- Lab helper `lablib.py` (chi-squared, index of coincidence, quadgram score): copy it when you need English scoring

## Solving workflow

1. Confirm it is a transposition: letter counts match English.
2. Try rail fence for 2–10 rails first (cheap).
3. For columnar: for each width that divides (or nearly divides) the length, try every column order; score by quadgrams.
4. Read the best; check the flag braces end up around the flag.

**If that fails:**
- Width too large for brute force: hill-climb over column orders.
- Double transposition: apply the attack twice (much harder; look for a hint or known plaintext).

## Worked example (verified in the local lab)

A short message where spaces were replaced by `_` and the letters were moved by a keyed columnar transposition.

Challenge files (`public/05/`): `README.txt`, `ciphertext.txt`

<!-- BEGIN demo-code s05 -->
_File: `challenges/cryptography/scripts/lab/solves/s05_transposition.py`_

```python
"""05 Columnar transposition: try every column count and column order; rank by quadgram score."""
from itertools import permutations
from common import pub, step, show, find_flag, done
from lablib import Quadgrams

ct = pub("05", "ciphertext.txt").strip()
show("ciphertext", ct)
Q = Quadgrams()


def decrypt(ct, order):
    cols = len(order)
    rows = len(ct) // cols
    chunks = {k: ct[i * rows:(i + 1) * rows] for i, k in enumerate(order)}   # column k written i-th
    return "".join(chunks[c][r] for r in range(rows) for c in range(cols))


step("Column count must divide the length (padded with 'x'); try 2..7 columns, all orders")
results = []
for cols in range(2, 8):
    if len(ct) % cols:
        continue
    for order in permutations(range(cols)):
        pt = decrypt(ct, order)
        results.append((Q.score(pt.replace("_", " ")), cols, order, pt))
results.sort(reverse=True)
show("candidates tried", len(results))
for s, cols, order, pt in results[:3]:
    print(f"    cols={cols} order={order} score={s:.0f}  {pt[:60]}")
pt = results[0][3]
show("best", pt)
done(find_flag(pt))
```
<!-- END demo-code s05 -->

Output of the verified run:

<!-- BEGIN demo-output s05 -->
```text
$ python3 solves/s05_transposition.py
ciphertext: e_or_rsnihpGumlramae_gtu_b_mLosetsttlia_edne_{moesyet_beenartaAl__et_hddfst_g_Fcnvt_}
[*] Column count must divide the length (padded with 'x'); try 2..7 columns, all orders
    candidates tried: 120
    cols=5 order=(2, 0, 3, 1, 4) score=-307  meet_at_the_old_bridge_after_sunset_and_bring_the_map_FLAG{c
    cols=5 order=(2, 0, 4, 1, 3) score=-332  mee_tat_hte_odl_brdige_faters_unste_an_dbrign_th_emapF_LAGc{
    cols=5 order=(3, 1, 4, 2, 0) score=-334  _meethat_tde_old_brifge_aster_tunse__andgbrin__theFmap_cLAG{
    best: meet_at_the_old_bridge_after_sunset_and_bring_the_map_FLAG{columns_move_letters_stay}
[+] FLAG: FLAG{columns_move_letters_stay}
```
<!-- END demo-output s05 -->

**Why it works:** only the true width and order put common English quadgrams (`THE_`, `FLAG`) back together, so they score highest.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s05 -->
_File: `challenges/cryptography/scripts/lab/solves/s05_transposition.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 05 Columnar transposition on Kali: confirm English letter counts, then try every width/column order.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/05
echo "[*] letter counts look English (E/T/A/O on top) -> letters moved, not replaced:"
tr -cd 'a-zA-Z' < $P/ciphertext.txt | fold -w1 | tr 'A-Z' 'a-z' | sort | uniq -c | sort -rn | head -5 | tr '\n' ' '; echo
python3 - "$P/ciphertext.txt" <<'PY' | tee /tmp/c05.txt
import itertools, sys
ct = open(sys.argv[1]).read().strip()
for w in range(2, 9):                                   # width = number of columns
    n, full = len(ct), len(ct) % w or w
    for order in itertools.permutations(range(w)):      # order in which columns were read out
        cols, pos = {}, 0
        for c in order:
            ln = n // w + (1 if c < (n % w) else 0)
            cols[c], pos = ct[pos:pos + ln], pos + ln
        pt = "".join(cols[c][r] for r in range(n // w + 1) for c in range(w) if r < len(cols[c]))
        if pt.startswith(("FLAG{",)) or "FLAG{" in pt and pt.count("_") > 5 and "}" in pt[pt.index("FLAG{"):]:
            print(f"width {w} order {order}: {pt}")
PY
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' /tmp/c05.txt | head -1)"
```
<!-- END demo-kali s05 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s05 -->
```text
$ bash solves/s05_transposition.sh
[*] letter counts look English (E/T/A/O on top) -> letters moved, not replaced:
     10 e       9 t       6 a       5 s       4 r 
width 5 order (2, 0, 3, 1, 4): meet_at_the_old_bridge_after_sunset_and_bring_the_map_FLAG{columns_move_letters_stay}
[+] FLAG: FLAG{columns_move_letters_stay}
```
<!-- END demo-kali-output s05 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Ignoring irregular columns (length not a multiple of the width): the last row is short.
- Scoring with single-letter frequencies (identical for every order!).

### Advanced techniques and variations

- Myszkowski transposition (repeated key letters).
- Route ciphers (spiral, snake): draw the grid and read the path.

## Quick reference

| Clue / situation | First action |
|---|---|
| English letter counts, scrambled order | Rail fence, then columnar brute force |
| Width > 9 | Hill climbing over orders |
