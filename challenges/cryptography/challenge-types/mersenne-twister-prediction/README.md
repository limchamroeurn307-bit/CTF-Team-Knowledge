# Mersenne Twister (MT19937) state recovery

> **Category:** Cryptography · Randomness · **Difficulty:** Intermediate · **Owner:** P2 · **Lab demo:** `solves/s37_mt19937.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Predictable PRNG seeds (time-based)](../weak-prng-seed/README.md) · [LFSR keystreams (Berlekamp-Massey)](../lfsr-keystream/README.md)
> **Practice first:** exercise C37 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Python's `random`, PHP's `mt_rand` and many others use MT19937. Its output is an invertible function of its 624-word state, so 624 consecutive 32-bit outputs give the full state and every future output.
- **Objective:** Untemper 624 outputs, clone the generator, predict the secret value.
- **Concepts:** Tempering and its inverse, generator state.
- **Typical difficulty:** Intermediate.

## Recognition

- A long list of 'random' 32-bit numbers (lottery draws, session IDs, tokens).
- Code using `random.getrandbits(32)` and later `random` for a key.

## Prerequisites

- 624 × 32 bits of output = full state.
- Tempering is XOR/shift steps; each can be undone.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Python | Untemper + `random.setstate` | see the worked example |
| randcrack | Library that does this (not used here) | `rc.submit(x)` × 624, `rc.predict_getrandbits(128)` |
| openssl enc | Decrypt AES/DES with a recovered key from the terminal | `openssl enc -d -aes-256-cbc -K <hex> -iv <hex> -in ct.bin` |

### Scripts and automation

- `openssl enc -d -aes-128-ecb -K <key> -nopad` for the final decryption

## Solving workflow

1. Collect 624 consecutive 32-bit outputs (in order).
2. Untemper each to get the state words.
3. Build a clone: `setstate((3, tuple(state + [624]), None))`.
4. Call the clone exactly as the target did next (`getrandbits(128)`).

**If that fails:**
- Outputs are not 32-bit (e.g. `randint(1, 6)`) → bits are lost; use a solver (z3 / symbolic MT) with more outputs.
- Gaps in the sequence → known offsets still work if you can place outputs in the stream.

## Worked example (verified in the local lab)

`lottery_draws.txt`: 624 `getrandbits(32)` values; the next `getrandbits(128)` became the AES-ECB key for `prize.enc`.

Challenge files (`public/37/`): `README.txt`, `lottery_draws.txt`, `prize.enc`

<!-- BEGIN demo-code s37 -->
_File: `challenges/cryptography/scripts/lab/solves/s37_mt19937.py`_

```python
"""37 Mersenne Twister prediction: 624 consecutive 32-bit outputs reveal the whole internal state
(untemper each output), so every later output, including the AES key, can be predicted."""
import random
from Crypto.Cipher import AES
from common import pub, step, show, done, find_flag


def untemper(y):
    y ^= y >> 18
    y ^= (y << 15) & 0xEFC60000
    t = y
    for _ in range(5):                           # invert y ^= (y << 7) & 0x9D2C5680
        t = y ^ ((t << 7) & 0x9D2C5680)
    y = t
    t = y
    for _ in range(3):                           # invert y ^= y >> 11
        t = y ^ (t >> 11)
    return t & 0xFFFFFFFF


draws = list(map(int, pub("37", "lottery_draws.txt").split()))
show("outputs", len(draws))
state = [untemper(v) for v in draws]
clone = random.Random()
clone.setstate((3, tuple(state + [624]), None))
step("Check: re-tempering the recovered state reproduces the draws, then predict the next getrandbits(128)")
key = clone.getrandbits(128).to_bytes(16, "big")
pt = AES.new(key, AES.MODE_ECB).decrypt(bytes.fromhex(pub("37", "prize.enc").strip()))
show("prize", pt.rstrip(b"\x00"))
done(find_flag(pt))
```
<!-- END demo-code s37 -->

Output of the verified run:

<!-- BEGIN demo-output s37 -->
```text
$ python3 solves/s37_mt19937.py
outputs: 624
[*] Check: re-tempering the recovered state reproduces the draws, then predict the next getrandbits(128)
    prize: b'FLAG{six_hundred_twenty_four_outputs}'
[+] FLAG: FLAG{six_hundred_twenty_four_outputs}
```
<!-- END demo-output s37 -->

**Why it works:** after setting the state from the untempered draws, the clone's next 128-bit output equals the target's next one.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s37 -->
_File: `challenges/cryptography/scripts/lab/solves/s37_mt19937.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 37 Mersenne Twister state recovery: untemper the 624 draws, clone the generator, predict getrandbits(128).
# (The randcrack package does the same; not used in this lab.) openssl decrypts the AES-ECB prize file.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
P=../public/37
echo "    $(wc -w < $P/lottery_draws.txt) draws"
KEY=$(python3 - $P/lottery_draws.txt <<'PY'
import random, sys
def untemper(y):
    y ^= y >> 18
    y ^= (y << 15) & 0xEFC60000
    t = y
    for _ in range(5): t = y ^ ((t << 7) & 0x9D2C5680)
    y = t = t & 0xFFFFFFFF
    for _ in range(3): t = y ^ (t >> 11)
    return t
draws = list(map(int, open(sys.argv[1]).read().split()))
clone = random.Random(); clone.setstate((3, tuple(map(untemper, draws)) + (624,), None))
print(clone.getrandbits(128).to_bytes(16, "big").hex())
PY
)
echo "    predicted key $KEY"
xxd -r -p $P/prize.enc | openssl enc -d -aes-128-ecb -K "$KEY" -nopad | tr -d '\0' | tee /tmp/pt.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
```
<!-- END demo-kali s37 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s37 -->
```text
$ bash solves/s37_mt19937.sh
624 draws
    predicted key 08ada63b77eb7b9a7f764d907760d4ca
FLAG{six_hundred_twenty_four_outputs}
[+] FLAG: FLAG{six_hundred_twenty_four_outputs}
```
<!-- END demo-kali-output s37 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Setting the index to 0 instead of 624 (that regenerates the same outputs again).
- Byte order of the predicted key (`to_bytes(16, 'big')` here).

### Advanced techniques and variations

- Predict backwards (untwist) to recover earlier outputs.
- Seed recovery from the first output when the seed is 32-bit.

## Quick reference

| Clue / situation | First action |
|---|---|
| 624 × 32-bit outputs | Untemper → clone → predict |
| Fewer or truncated outputs | z3 / symbolic MT |
