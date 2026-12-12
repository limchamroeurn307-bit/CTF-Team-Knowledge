# Bitwise transformation chains

> **Category:** Cryptography · XOR · **Difficulty:** Beginner → Intermediate · **Owner:** P2 · **Lab demo:** `solves/s15_bitwise.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Single-byte XOR](../single-byte-xor/README.md) · [Binary (bit strings)](../binary-encoding/README.md)
> **Practice first:** exercise C15 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** A custom 'encryption' made of reversible byte operations (XOR with position, rotate, nibble swap, add).
- **Objective:** Invert each step in reverse order.
- **Concepts:** Inverse operations: ROL↔ROR, XOR↔XOR, ADD↔SUB mod 256, nibble swap↔itself.
- **Typical difficulty:** Beginner when source is given; RE skills needed when it isn't.

## Recognition

- `encrypt.py` (or a binary) with a loop of `^`, `<<`, `>>`, `&`, `|`.
- Output hex the same length as the flag.

## Prerequisites

- Rotations on 8 bits: `rol(x,n) = ((x<<n)|(x>>(8-n))) & 0xFF`.
- Order matters: undo the **last** operation first.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Python | Write `decrypt` mirroring `encrypt` | see the worked example |
| z3 | When an inverse is hard to write by hand | `Solver().add(enc(x) == c)` |

### Scripts and automation

- Reverse-engineering [constraint solving](../../../reverse-engineering/challenge-types/constraint-solving-z3/README.md) for non-invertible-looking chains

## Solving workflow

1. List the operations in order.
2. Write the inverse of each and apply them in reverse order.
3. Test: `encrypt(decrypt(c)) == c` on the given output.
4. Read the flag.

**If that fails:**
- Byte-by-byte brute force: if each output byte depends only on one input byte and its index, try 256 values per position.

## Worked example (verified in the local lab)

`encrypt.py` XORs each byte with 7·i, rotates left by 3 and swaps nibbles.

Challenge files (`public/15/`): `encrypt.py`, `output.hex`

<!-- BEGIN demo-code s15 -->
_File: `challenges/cryptography/scripts/lab/solves/s15_bitwise.py`_

```python
"""15 Bitwise transformations: invert each step of encrypt.py in reverse order."""
from common import pub, step, show, find_flag, done

out = bytes.fromhex(pub("15", "output.hex").strip())
show("encrypt.py", pub("15", "encrypt.py"), 400)
step("Forward: x = ch ^ (7i) -> rol(x,3) -> swap nibbles. Reverse: swap nibbles -> ror(x,3) -> ^ (7i)")


def ror(x, n):
    return ((x >> n) | (x << (8 - n))) & 0xFF


dec = []
for i, y in enumerate(out):
    x = ((y & 0x0F) << 4) | (y >> 4)       # nibble swap is its own inverse
    x = ror(x, 3)                          # inverse of rol 3
    dec.append(x ^ (i * 7 & 0xFF))         # XOR is its own inverse
pt = bytes(dec)
show("decrypted", pt)
done(find_flag(pt))
```
<!-- END demo-code s15 -->

Output of the verified run:

<!-- BEGIN demo-output s15 -->
```text
$ python3 solves/s15_bitwise.py
encrypt.py: def rol(x, n):
    return ((x << n) | (x >> (8 - n))) & 0xFF

def encrypt(data: bytes) -> bytes:
    out = []
    for i, ch in enumerate(data):
        x = ch ^ (i * 7 & 0xFF)
        x = rol(x, 3)
        x = ((x & 0x0F) << 4) | (x >> 4)
        out.append(x)
    return bytes(out)
[*] Forward: x = ch ^ (7i) -> rol(x,3) -> swap nibbles. Reverse: swap nibbles -> ror(x,3) -> ^ (7i)
    decrypted: b'FLAG{undo_each_step_backwards}'
[+] FLAG: FLAG{undo_each_step_backwards}
```
<!-- END demo-output s15 -->

**Why it works:** each operation is a bijection on a byte, so applying the inverses in reverse order restores the input.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s15 -->
_File: `challenges/cryptography/scripts/lab/solves/s15_bitwise.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 15 Bitwise chain on Kali: read encrypt.py, then run the inverse steps in reverse order (python3 one-liner).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/15
grep -E 'x = |x \^' $P/encrypt.py
OUT=$(python3 -c "
c = bytes.fromhex(open('$P/output.hex').read().strip())
ror = lambda x, n: ((x >> n) | (x << (8 - n))) & 0xFF
print(bytes(ror(((b & 0x0F) << 4) | (b >> 4), 3) ^ (i * 7 & 0xFF) for i, b in enumerate(c)).decode())")
echo "[*] decrypted: $OUT"
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' <<<"$OUT" | head -1)"
```
<!-- END demo-kali s15 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s15 -->
```text
$ bash solves/s15_bitwise.sh
x = ch ^ (i * 7 & 0xFF)
        x = rol(x, 3)
        x = ((x & 0x0F) << 4) | (x >> 4)
[*] decrypted: FLAG{undo_each_step_backwards}
[+] FLAG: FLAG{undo_each_step_backwards}
```
<!-- END demo-kali-output s15 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Inverting in the original order.
- Forgetting `& 0xFF` (Python ints don't overflow).

### Advanced techniques and variations

- Operations that mix neighbouring bytes (CBC-like chaining): invert from the end or use z3.
- Lookup-table S-boxes: build the inverse table.

## Quick reference

| Clue / situation | First action |
|---|---|
| `encrypt.py` with bit ops | Inverse ops, reverse order |
| Each output byte independent | 256 tries per position |
