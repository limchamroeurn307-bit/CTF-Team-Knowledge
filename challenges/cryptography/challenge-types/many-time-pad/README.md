# Many-time pad (keystream reuse across many messages)

> **Category:** Cryptography · Symmetric · **Difficulty:** Intermediate · **Owner:** P2 · **Lab demo:** `solves/s40_many_time_pad.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Stream cipher key/nonce reuse (CTR, ChaCha20)](../stream-nonce-reuse/README.md) · [Single-byte XOR](../single-byte-xor/README.md) · [Repeating-key XOR](../repeating-key-xor/README.md)
> **Practice first:** exercise C40 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Many messages XORed with the same keystream: each column (byte position) across all messages is a single-byte XOR problem, solvable by English statistics, then finished by hand with cribs.
- **Objective:** Recover the keystream column by column and read all messages.
- **Concepts:** Column-wise single-byte XOR, English scoring, crib dragging.
- **Typical difficulty:** Intermediate.

## Recognition

- Many ciphertexts of similar length from the same key/nonce.
- One-time pad or CTR with a fixed nonce used more than once.

## Prerequisites

- [Single-byte XOR](../single-byte-xor/README.md) scoring.
- Space XOR letter flips the letter's case: spaces are the strongest signal.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Python | Score each column, then fix with cribs | see the worked example |
| MTP / cribdrag tools | Interactive crib dragging (not used here) | manual |
| CyberChef | Try XOR keys on single lines | *XOR* |

### Scripts and automation

- `challenges/cryptography/scripts/xor_breaker.py` scoring ideas apply per column

## Solving workflow

1. Align ciphertexts by position.
2. For each column, pick the key byte that makes the most bytes letters/spaces (weight common letters).
3. Read the result; fix wrong columns with known words (cribs) like `flag: FLAG{`.
4. Columns covered by only one message need guessing from context.

**If that fails:**
- Known plaintext for one message → [nonce reuse](../stream-nonce-reuse/README.md) directly.
- Very few messages (2–3) → crib dragging is the main method.

## Worked example (verified in the local lab)

`messages.txt`: 21 AES-CTR ciphertexts with the same key and nonce; the last is the flag line.

Challenge files (`public/40/`): `README.txt`, `messages.txt`

<!-- BEGIN demo-code s40 -->
_File: `challenges/cryptography/scripts/lab/solves/s40_many_time_pad.py`_

```python
"""40 Many-time pad: CTR with a reused nonce gives every message the same keystream. For each column
pick the keystream byte that turns all messages into lowercase text/spaces (spaces score highest)."""
from common import pub, step, show, done, find_flag

cts = [bytes.fromhex(l) for l in pub("40", "messages.txt").split()]
show("messages", f"{len(cts)}, lengths {min(map(len, cts))}-{max(map(len, cts))}")


FREQ = b" etaoinshrdlcumwfgypbvkjxqz"


def score(b):
    if b in FREQ:
        return 30 - FREQ.index(b)                    # space and common letters score highest
    return 1 if 32 <= b < 127 else -50


step("Statistics: per column, the keystream byte that makes the column look most like English")
ks = bytearray()
for col in range(max(map(len, cts))):
    column = [c[col] for c in cts if len(c) > col]
    ks.append(max(range(256), key=lambda k: sum(score(b ^ k) for b in column)))
step("Crib: one line should start with 'flag: FLAG{'. Try it at the start of each line and keep the line "
     "where it turns the same columns of all other lines into lowercase words; fixes the first columns")
crib = b"flag: FLAG{"
best = max(((sum(score(c[j] ^ cc[j] ^ crib[j]) for c in cts for j in range(len(crib)) if len(c) > j), li)
            for li, cc in enumerate(cts)))
li = best[1]
for j in range(len(crib)):
    ks[j] = cts[li][j] ^ crib[j]
pts = [bytes(a ^ b for a, b in zip(c, ks)) for c in cts]
for p in pts[:3] + pts[-1:]:
    print("    " + p.decode(errors="replace"))
done(find_flag(pts[-1]) or next((find_flag(p) for p in pts if find_flag(p)), None))
```
<!-- END demo-code s40 -->

Output of the verified run:

<!-- BEGIN demo-output s40 -->
```text
$ python3 solves/s40_many_time_pad.py
messages: 21, lengths 35-52
[*] Statistics: per column, the keystream byte that makes the column look most like English
[*] Crib: one line should start with 'flag: FLAG{'. Try it at the start of each line and keep the line where it turns the same columns of all other lines into lowercase words; fixes the first columns
    the backup finished at midnight without any errors
    please remember to rotate the database passwords
    the new interns start on monday morning at nine
    flag: FLAG{many_time_pad_is_no_pad}
[+] FLAG: FLAG{many_time_pad_is_no_pad}
```
<!-- END demo-output s40 -->

**Why it works:** with 21 messages per column, the right key byte turns most bytes into spaces and common letters; the crib fixes the first columns where statistics were weakest.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s40 -->
_File: `challenges/cryptography/scripts/lab/solves/s40_many_time_pad.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 40 Many-time pad: 21 lines share one keystream. Per column, pick the key byte that makes the column look like
# lowercase English; then fix the first columns with the crib 'flag: FLAG{'. Tools like mtp help interactively.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
python3 - ../public/40/messages.txt <<'PY' | tee /tmp/pt.txt
import sys
cts = [bytes.fromhex(l) for l in open(sys.argv[1]).read().split()]
F = b" etaoinshrdlcumwfgypbvkjxqz"
score = lambda b: 30 - F.index(b) if b in F else (1 if 32 <= b < 127 else -50)
ks = bytearray(max(range(256), key=lambda k: sum(score(c[i] ^ k) for c in cts if len(c) > i))
               for i in range(max(map(len, cts))))
crib = b"flag: FLAG{"
li = max(range(len(cts)), key=lambda l: sum(score(c[j] ^ cts[l][j] ^ crib[j]) for c in cts for j in range(len(crib))))
ks[:len(crib)] = bytes(a ^ b for a, b in zip(cts[li], crib))
for c in cts:
    print(bytes(a ^ b for a, b in zip(c, ks)).decode(errors="replace"))
PY
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
```
<!-- END demo-kali s40 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s40 -->
```text
$ bash solves/s40_many_time_pad.sh
the backup finished at midnight without any errors
please remember to rotate the database passwords
the new interns start on monday morning at nine
lunch will be provided in the large meeting room
do not forget to lock the server room door tonight
the printer on the second floor is broken again
we moved the weekly meeting to thursday afternoon
the vpn certificate expires at the end of the montl
security training is mandatory for every employee
the coffee machine has been repaired by the vendor
our website traffic doubled after the announcement
please submit your expense reports before friday
the fire alarm test is scheduled for wednesday nooj
remember that the parking lot will be closed today
the quarterly review slides are in the shared driva
two new laptops arrived and need to be configured
the firewall rules were updated by the network teai
customer feedback has been mostly positive this wea 
the elevator in building b is under maintenance nos
we are hiring two more engineers for the cloud teai
flag: FLAG{many_time_pad_is_no_pad}
[+] FLAG: FLAG{many_time_pad_is_no_pad}
```
<!-- END demo-kali-output s40 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Simple 'printable' scoring: too many key bytes tie; weight spaces and frequent letters.
- Ignoring that late columns have fewer messages.

### Advanced techniques and variations

- Language models / quadgram scoring across lines for the last columns.
- Visual version: two images XORed with the same pad.

## Quick reference

| Clue / situation | First action |
|---|---|
| Many messages, same keystream | Column-wise scoring + cribs |
