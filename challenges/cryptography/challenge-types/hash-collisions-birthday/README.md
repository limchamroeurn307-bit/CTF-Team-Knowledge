# Hash collisions and the birthday bound

> **Category:** Cryptography · Hashes · **Difficulty:** Beginner → Intermediate · **Owner:** P2 · **Lab demo:** `solves/s43_birthday.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Hash length extension](../hash-length-extension/README.md) · [MACs with short or truncated tags](../truncated-mac/README.md)
> **Practice first:** exercise C43 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** For an n-bit hash, a collision (two inputs, same hash) is expected after about 2^(n/2) random inputs. Truncated hashes (32, 48, 64 bits) are therefore easy to collide.
- **Objective:** Find m1 ≠ m2 with the same truncated hash.
- **Concepts:** Birthday paradox, collision vs. preimage, hash tables.
- **Typical difficulty:** Beginner → Intermediate.

## Recognition

- A 'fast hash' or checksum of 32–64 bits used to compare files or authenticate.
- Server asks for two different inputs with the same hash.
- MD5 with chosen-prefix requirements → use real collision tools.

## Prerequisites

- Collision ≈ 2^(n/2) tries; second preimage ≈ 2^n.
- Store hash → input in a dictionary.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Python | Random inputs + dictionary | see the worked example |
| hashclash / fastcoll | Real MD5 identical-prefix and chosen-prefix collisions | `fastcoll -p prefix.bin` |
| Pollard rho (cycle finding) | Collisions with little memory | Floyd/Brent on h(h(x)) |

### Scripts and automation

- `os.urandom(8)` inputs avoid accidental duplicates

## Solving workflow

1. Find the effective hash size (e.g. first 4 bytes of SHA-256 = 32 bits).
2. Hash random inputs, store each; stop when a hash repeats with a different input.
3. Submit both inputs in the expected format.

**If that fails:**
- Need a specific hash (preimage) → 2^n work: only feasible for ≤ ~40 bits.
- Full MD5/SHA-1 → use published collision tools and known colliding PDFs.

## Worked example (verified in the local lab)

Service on port 6043: `submit <hex m1> <hex m2>` gives the flag if m1 ≠ m2 and the first 4 bytes of their SHA-256 match.

Challenge files (`public/43/`): `README.txt`

<!-- BEGIN demo-code s43 -->
_File: `challenges/cryptography/scripts/lab/solves/s43_birthday.py`_

```python
"""43 Birthday attack: a 32-bit hash collides after about 2^16 random inputs (sqrt of 2^32)."""
import hashlib
import random
from common import Remote, step, show, done, find_flag

rnd = random.Random(43)   # seeded only so the documented output is reproducible; os.urandom works the same
seen = {}
n = 0
while True:
    m = rnd.randbytes(8)
    h = hashlib.sha256(m).digest()[:4]
    n += 1
    if h in seen and seen[h] != m:
        break
    seen[h] = m
show("tries", f"{n:,} (expected about {int((2 ** 32) ** 0.5):,})")
show("collision", f"{seen[h].hex()} / {m.hex()} -> {h.hex()}")
r = Remote(6043)
r.recvline()
res = r.ask(f"submit {seen[h].hex()} {m.hex()}")
show("server", res)
done(find_flag(res))
```
<!-- END demo-code s43 -->

Output of the verified run:

<!-- BEGIN demo-output s43 -->
```text
$ python3 solves/s43_birthday.py
tries: 43,356 (expected about 65,536)
    collision: aa3ef45920bcb31f / 1432de38f3c5aa00 -> 08c02a34
    server: collision! FLAG{birthday_bound_on_32_bits}
[+] FLAG: FLAG{birthday_bound_on_32_bits}
```
<!-- END demo-output s43 -->

**Why it works:** 32 bits means about 2^16 ≈ 65,000 random inputs before two match; that takes under a second.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s43 -->
_File: `challenges/cryptography/scripts/lab/solves/s43_birthday.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 43 Birthday attack on a 32-bit hash: python3 hashes random inputs until two first-4-byte prefixes match
# (about 2^16 tries), then the pair goes to the service over ncat.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
read -r M1 M2 < <(python3 - <<'PY'
import hashlib, random, sys
rnd = random.Random(43)          # seeded only for a reproducible demo; os.urandom works the same
seen, n = {}, 0
while True:
    m = rnd.randbytes(8); h = hashlib.sha256(m).digest()[:4]; n += 1
    if h in seen and seen[h] != m:
        print(f"    {n:,} tries, prefix {h.hex()}", file=sys.stderr); print(seen[h].hex(), m.hex()); break
    seen[h] = m
PY
)
coproc NC { ncat 127.0.0.1 6043; }
exec {IN}<&"${NC[0]}" {OUT}>&"${NC[1]}"
read -t 5 -r _ <&$IN
echo "    check: $(printf %s $M1 | xxd -r -p | sha256sum | cut -c1-8) = $(printf %s $M2 | xxd -r -p | sha256sum | cut -c1-8)"
printf 'submit %s %s\n' $M1 $M2 >&$OUT; read -t 5 -r R <&$IN
echo "    $R" | tee /tmp/pt.txt
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
```
<!-- END demo-kali s43 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s43 -->
```text
$ bash solves/s43_birthday.sh
43,356 tries, prefix 08c02a34
    check: 08c02a34 = 08c02a34
    collision! FLAG{birthday_bound_on_32_bits}
[+] FLAG: FLAG{birthday_bound_on_32_bits}
```
<!-- END demo-kali-output s43 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Looking for a preimage of a given hash (2^32) instead of any collision (2^16).
- Using inputs that may repeat (counter overflow, low-entropy random).

### Advanced techniques and variations

- SHAttered (SHA-1, 2017) and chosen-prefix collisions (2020).
- Multicollisions in iterated hashes (Joux).

## Quick reference

| Clue / situation | First action |
|---|---|
| Any two inputs, short hash | Birthday search ~2^(n/2) |
| MD5 with structure | fastcoll / hashclash |
