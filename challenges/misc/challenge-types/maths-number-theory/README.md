# Maths and number theory puzzles

> **Category:** Misc · Maths · **Difficulty:** Beginner → Intermediate · **Owner:** all · **Lab demo:** `solves/s13_number_theory.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Algorithmic programming challenges](../algorithmic-challenges/README.md)
> **Practice first:** exercise M13 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Puzzles built on modular arithmetic: systems of congruences (CRT), modular inverses, primes, gcd, big integers turned into bytes.
- **Objective:** Translate the story into equations and let a library solve them.
- **Concepts:** CRT, extended Euclid, modular inverse, integer ↔ bytes.
- **Typical difficulty:** Beginner → Intermediate.

## Recognition

- 'x leaves remainder r when divided by m' style statements.
- Huge integers that are really encoded text.

## Prerequisites

- CRT needs pairwise coprime moduli (else check consistency with gcd).
- `int.to_bytes((n.bit_length() + 7) // 8, 'big')`.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| sympy | crt, factorint, discrete_log, isprime | `sympy.ntheory.modular.crt(ms, rs)` |
| SageMath / PARI-GP | Heavier number theory | `chinese(...)` / `crt(...)` |
| Python big ints | Exact arithmetic | `pow(a, -1, m)` |

### Scripts and automation

- The crypto guides cover the same maths under attack scenarios (RSA, Håstad, Pohlig-Hellman)

## Solving workflow

1. Write the conditions as equations.
2. Check the theory (coprime moduli, existence).
3. Solve with a library; verify by plugging the answer back in.
4. Decode the number (bytes, base conversion, digits → letters).

**If that fails:**
- Non-coprime moduli → generalised CRT (sympy handles it, or reduce pairwise).
- Diophantine equations → extended Euclid or lattice methods.

## Worked example (verified in the local lab)

`lock.txt`: six congruences with 64-bit prime moduli; the smallest x, as bytes, is the combination.

Challenge files (`public/13/`): `lock.txt`

<!-- BEGIN demo-code s13 -->
_File: `challenges/misc/scripts/lab/solves/s13_number_theory.py`_

```python
"""13 Number theory: six congruences with pairwise coprime moduli have exactly one solution below their product
(Chinese Remainder Theorem). Solve it and read x as bytes."""
import re
from sympy.ntheory.modular import crt
from Crypto.Util.number import long_to_bytes
from common import pub, step, show, done, find_flag

pairs = [(int(m), int(r)) for m, r in re.findall(r"x mod (\d+) = (\d+)", pub("13", "lock.txt").read_text())]
show("congruences", len(pairs))
x, N = crt([m for m, _ in pairs], [r for _, r in pairs])
show("product of moduli (bits)", int(N).bit_length())
show("x (bits)", int(x).bit_length())
step("CRT by hand would be: x = sum(r_i * N_i * inverse(N_i, m_i)) mod N, with N_i = N / m_i")
text = long_to_bytes(int(x))
show("bytes", text)
done(find_flag(text))
```
<!-- END demo-code s13 -->

Output of the verified run:

<!-- BEGIN demo-output s13 -->
```text
$ python3 solves/s13_number_theory.py
congruences: 6
    product of moduli (bits): 381
    x (bits): 303
[*] CRT by hand would be: x = sum(r_i * N_i * inverse(N_i, m_i)) mod N, with N_i = N / m_i
    bytes: b'FLAG{chinese_remainders_unlock_vaults}'
[+] FLAG: FLAG{chinese_remainders_unlock_vaults}
```
<!-- END demo-output s13 -->

**Why it works:** the moduli are coprime and their product (384 bits) is larger than x, so CRT returns x itself.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s13 -->
_File: `challenges/misc/scripts/lab/solves/s13_number_theory.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 13 CRT from a Kali terminal: grep pulls the (modulus, remainder) pairs, python's sympy solves the system
# (PARI/GP: `chinese([Mod(r1,m1), ...])`; SageMath: `crt(rs, ms)`).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=13; L=../public/$N/lock.txt
grep -oP 'x mod \K\d+(?= = )' $L > /tmp/mods$N; grep -oP ' = \K\d+' $L > /tmp/rems$N; paste /tmp/mods$N /tmp/rems$N
python3 -c "from sympy.ntheory.modular import crt
m = [int(l) for l in open('/tmp/mods$N')]; r = [int(l) for l in open('/tmp/rems$N')]
x = int(crt(m, r)[0]); print(x.to_bytes((x.bit_length() + 7) // 8, 'big').decode())" | tee /tmp/m$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/m$N | head -1)"
```
<!-- END demo-kali s13 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s13 -->
```text
$ bash solves/s13_number_theory.sh
9470548455909781067	4974823052799940231
13718697383309601083	8652729656195285570
11398277129000570509	1797060733912346887
16034453700530068073	4608885500245425577
14965504178871378277	10910477328323755125
11267598040817924693	3182556275020421981
FLAG{chinese_remainders_unlock_vaults}
[+] FLAG: FLAG{chinese_remainders_unlock_vaults}
```
<!-- END demo-kali-output s13 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Using floats.
- Forgetting that CRT gives x mod N, so N must exceed the hidden value.

### Advanced techniques and variations

- Multiplicative order and primitive roots puzzles.
- Linear recurrences mod p (matrix exponentiation).

## Quick reference

| Clue / situation | First action |
|---|---|
| 'remainder r when divided by m' ×n | CRT |
| Big integer answer | to_bytes |
