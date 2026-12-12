# Timing side channels

> **Category:** Cryptography · Oracles & side channels · **Difficulty:** Intermediate · **Owner:** P2 · **Lab demo:** `solves/s39_timing.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [MACs with short or truncated tags](../truncated-mac/README.md) · [CBC padding oracle](../cbc-padding-oracle/README.md)
> **Practice first:** exercise C39 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** A comparison that stops at the first wrong character (or does extra work per correct one) answers faster for worse guesses. Measuring response time reveals the secret one character at a time.
- **Objective:** Recover the secret by timing guesses position by position.
- **Concepts:** Early-exit comparisons, noise, repeated measurements.
- **Typical difficulty:** Intermediate (lab); Advanced over real networks.

## Recognition

- Checker for a token/password with no lockout.
- Source with `for a, b in zip(x, y): if a != b: return False` and a delay, or `==` on strings in slow languages.
- Hint words: timing, sleep, constant time.

## Prerequisites

- Time each request with a high-resolution clock.
- Take the minimum (or median) of several tries per guess to filter noise.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| pwntools | Scripted talk to `nc` oracle services | `r = remote(host, port); r.sendline(...); r.recvline()` |
| bash `$EPOCHREALTIME` | Microsecond timestamps around each request | `t0=$EPOCHREALTIME; …; t1=$EPOCHREALTIME` |
| Python `time.perf_counter` | Precise timing | `t0 = perf_counter()` |

### Scripts and automation

- `solves/common.py` `Remote(port)` (lab helper)

## Solving workflow

1. Measure the baseline time for an all-wrong guess.
2. For position i: try every character, measure each several times, keep the slowest.
3. Check the jump in time matches one 'correct char' step; repeat for the next position.
4. Submit the full secret.

**If that fails:**
- Differences too small → more samples per guess, statistics (median, t-test), run close to the target.
- Power/cache side channels: same idea, different measurement.

## Worked example (verified in the local lab)

Service on port 6039: `check <token>` sleeps 30 ms per correct leading character of an 8-hex-digit token.

Challenge files (`public/39/`): `README.txt`

<!-- BEGIN demo-code s39 -->
_File: `challenges/cryptography/scripts/lab/solves/s39_timing.py`_

```python
"""39 Timing side channel: the check sleeps after each correct character, so the right next
character makes the reply measurably slower. Recover the token one character at a time."""
import time
from common import Remote, step, show, done, find_flag

r = Remote(6039)
r.recvline()


def timed(guess):
    t0 = time.perf_counter()
    r.ask("check " + guess)
    return time.perf_counter() - t0


known = ""
step("For each position: time every hex digit (best of 2 runs); the slowest one is correct")
for pos in range(8):
    times = {}
    for ch in "0123456789abcdef":
        times[ch] = min(timed((known + ch).ljust(8, "x")) for _ in range(2))
    ch = max(times, key=times.get)
    known += ch
    print(f"    pos {pos}: '{ch}' {times[ch] * 1000:.0f} ms (next best {sorted(times.values())[-2] * 1000:.0f} ms)")
res = r.ask("check " + known)
show("token", known)
show("server", res)
done(find_flag(res))
```
<!-- END demo-code s39 -->

Output of the verified run:

<!-- BEGIN demo-output s39 -->
```text
$ python3 solves/s39_timing.py
[*] For each position: time every hex digit (best of 2 runs); the slowest one is correct
    pos 0: 'a' 30 ms (next best 0 ms)
    pos 1: '2' 60 ms (next best 30 ms)
    pos 2: '2' 91 ms (next best 61 ms)
    pos 3: '5' 121 ms (next best 91 ms)
    pos 4: '4' 151 ms (next best 121 ms)
    pos 5: 'd' 181 ms (next best 151 ms)
    pos 6: '5' 211 ms (next best 181 ms)
    pos 7: '8' 242 ms (next best 211 ms)
    token: a2254d58
    server: granted: FLAG{each_correct_char_takes_longer}
[+] FLAG: FLAG{each_correct_char_takes_longer}
```
<!-- END demo-output s39 -->

**Why it works:** each correct character adds 30 ms, so the slowest candidate at each position is the right one.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s39 -->
_File: `challenges/cryptography/scripts/lab/solves/s39_timing.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 39 Timing attack from a Kali terminal: bash's \$EPOCHREALTIME (microseconds) around each ncat request.
# For each position keep the hex digit with the slowest reply (best of 2 to filter noise).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
coproc NC { ncat 127.0.0.1 6039; }
exec {IN}<&"${NC[0]}" {OUT}>&"${NC[1]}"
read -t 5 -r _ <&$IN
us() { local t0=$EPOCHREALTIME; printf 'check %s\n' "$1" >&$OUT; read -t 5 -r R <&$IN; local t1=$EPOCHREALTIME
       echo $(( 10#${t1/./} - 10#${t0/./} )); }
known=""
for pos in 0 1 2 3 4 5 6 7; do
  best=""; bt=0
  for ch in 0 1 2 3 4 5 6 7 8 9 a b c d e f; do
    g=$(printf '%-8s' "$known$ch" | tr ' ' x)
    a=$(us "$g"); b=$(us "$g"); t=$(( a < b ? a : b ))
    (( t > bt )) && { bt=$t; best=$ch; }
  done
  known+=$best; echo "    pos $pos: '$best' $((bt / 1000)) ms"
done
printf 'check %s\n' "$known" >&$OUT; read -t 5 -r R <&$IN
echo "    token $known -> $R" | tee /tmp/pt.txt
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
```
<!-- END demo-kali s39 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s39 -->
```text
$ bash solves/s39_timing.sh
pos 0: 'a' 30 ms
    pos 1: '2' 60 ms
    pos 2: '2' 90 ms
    pos 3: '5' 120 ms
    pos 4: '4' 151 ms
    pos 5: 'd' 181 ms
    pos 6: '5' 211 ms
    pos 7: '8' 241 ms
    token a2254d58 -> granted: FLAG{each_correct_char_takes_longer}
[+] FLAG: FLAG{each_correct_char_takes_longer}
```
<!-- END demo-kali-output s39 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Single measurements on a noisy network.
- Forgetting to pad the guess to full length (some checkers reject short input early).

### Advanced techniques and variations

- `hmac.compare_digest` / constant-time compare prevents this.
- Remote timing attacks need thousands of samples per guess.

## Quick reference

| Clue / situation | First action |
|---|---|
| Checker slower for better guesses | Char-by-char timing, keep the slowest |
