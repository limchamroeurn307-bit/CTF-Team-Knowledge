# Constraint solving with z3

> **Category:** Reverse Engineering · Static analysis · **Difficulty:** Intermediate · **Owner:** P1 · **Lab demo:** `solves/s04_constraints.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Algorithm reversing (invertible transforms)](../algorithm-reversing/README.md) · bitwise-transforms
> **Practice first:** exercise R04 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** The check is a set of equations on input characters (sums, products, XORs) that is tedious to invert by hand; an SMT solver finds an input satisfying all of them.
- **Objective:** Translate the checks into solver constraints and get the model.
- **Concepts:** Symbolic variables, bit-vectors (fixed-width arithmetic), satisfiability.
- **Typical difficulty:** Intermediate.

## Recognition

- Dozens of `if (a*s[3] + b*s[7] - c*s[1] != N) return 0;` lines.
- Checks mix several characters, so no single byte can be brute-forced alone.
- Challenge says *constraints*, *equations*, *keygen*.

## Prerequisites

- z3 basics: `BitVec('x', 8)`, `Solver()`, `add`, `check() == sat`, `model()`.
- Use bit-vectors wide enough to avoid wrap-around that C doesn't have (or exactly as wide as C, if C wraps).
- Add printable-range constraints to avoid junk solutions.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| z3 (Python) | SMT solver | `pip install z3-solver` |
| Ghidra / IDA Free / Binary Ninja | Decompile to C-like code; rename variables as you understand them | Ghidra: *File → Import*, then *Window → Decompile* |
| angr | Symbolic execution of the whole binary (find the path to *Correct*) | `proj.factory.simulation_manager().explore(find=...)` |

### Scripts and automation

- `challenges/reverse-engineering/scripts/re_triage.py <file>` (format, stripped, packer, interesting imports/strings, which guide)
- Regex extraction of conditions from decompiler text (see the worked example)

## Solving workflow

1. Copy all conditions from the decompiler.
2. Create one variable per input character; constrain them to printable ASCII (and the known `FLAG{` prefix).
3. Translate each condition (watch types: `char` 8-bit, `int` 32-bit).
4. `check()`; read the model; verify with the binary.
5. `unsat` → a condition was translated wrong; add them one at a time to find it.

**If that fails:**
- Many solutions: add the flag-format constraints.
- Whole-program logic too messy to copy: angr symbolic execution.

## Worked example (verified in the local lab)

The checker has 41 linear equations on 3 characters each plus XORs of neighbours. The C source stands in for decompiler output.

Challenge files (`public/04/`): `04_constraints.c`, `crackme`

<!-- BEGIN lab-source public/04/04_constraints.c -->
_Vulnerable code: `challenges/reverse-engineering/scripts/lab/public/04/04_constraints.c`_

```c
#include <stdio.h>
#include <string.h>
/* Many arithmetic constraints on the input characters: easier to solve than to reverse by hand. */
int check(const unsigned char *s) {
    if (5 * s[0] + 2 * s[1] - 8 * s[22] != -306) return 0;
    if (1 * s[9] + 3 * s[23] - 6 * s[3] != -10) return 0;
    if (6 * s[5] + 4 * s[9] - 9 * s[13] != 137) return 0;
    if (8 * s[14] + 4 * s[6] - 7 * s[2] != 709) return 0;
    if (9 * s[26] + 9 * s[4] - 5 * s[14] != 1757) return 0;
    if (9 * s[4] + 1 * s[16] - 5 * s[6] != 706) return 0;
    if (7 * s[26] + 1 * s[22] - 6 * s[20] != 328) return 0;
    if (7 * s[21] + 2 * s[2] - 5 * s[14] != 376) return 0;
    if (8 * s[12] + 8 * s[2] - 2 * s[18] != 1130) return 0;
    if (5 * s[13] + 1 * s[7] - 3 * s[8] != 386) return 0;
    if (2 * s[5] + 8 * s[1] - 3 * s[19] != 533) return 0;
    if (6 * s[19] + 5 * s[24] - 6 * s[14] != 582) return 0;
    if (5 * s[15] + 3 * s[3] - 2 * s[4] != 547) return 0;
    if (4 * s[25] + 3 * s[13] - 5 * s[4] != 106) return 0;
    if (7 * s[13] + 1 * s[19] - 7 * s[6] != 167) return 0;
    if (5 * s[15] + 2 * s[23] - 9 * s[24] != -250) return 0;
    if (3 * s[19] + 2 * s[1] - 1 * s[17] != 342) return 0;
    if (4 * s[21] + 4 * s[18] - 4 * s[17] != 388) return 0;
    if (9 * s[21] + 6 * s[5] - 4 * s[24] != 1119) return 0;
    if (7 * s[14] + 8 * s[24] - 2 * s[23] != 1381) return 0;
    if (6 * s[15] + 3 * s[17] - 7 * s[26] != 124) return 0;
    if (4 * s[13] + 5 * s[10] - 9 * s[25] != -174) return 0;
    if (9 * s[11] + 8 * s[10] - 4 * s[15] != 799) return 0;
    if (1 * s[7] + 2 * s[6] - 4 * s[4] != -174) return 0;
    if (8 * s[21] + 6 * s[1] - 8 * s[17] != 472) return 0;
    if (6 * s[3] + 5 * s[26] - 1 * s[15] != 935) return 0;
    if (3 * s[6] + 9 * s[26] - 2 * s[21] != 1222) return 0;
    if (7 * s[9] + 6 * s[26] - 2 * s[20] != 1388) return 0;
    if (6 * s[9] + 8 * s[8] - 7 * s[20] != 736) return 0;
    if (8 * s[24] + 1 * s[8] - 7 * s[6] != 300) return 0;
    if (7 * s[23] + 6 * s[8] - 2 * s[2] != 1126) return 0;
    if ((s[0] ^ s[1]) != 10) return 0;
    if ((s[1] ^ s[2]) != 13) return 0;
    if ((s[2] ^ s[3]) != 6) return 0;
    if ((s[3] ^ s[4]) != 60) return 0;
    if ((s[4] ^ s[5]) != 23) return 0;
    if ((s[5] ^ s[6]) != 9) return 0;
    if ((s[6] ^ s[7]) != 17) return 0;
    if ((s[7] ^ s[8]) != 43) return 0;
    if ((s[8] ^ s[9]) != 37) return 0;
    if ((s[9] ^ s[10]) != 73) return 0;
    if ((s[10] ^ s[11]) != 108) return 0;
    if ((s[11] ^ s[12]) != 59) return 0;
    if ((s[12] ^ s[13]) != 11) return 0;
    if ((s[13] ^ s[14]) != 48) return 0;
    if ((s[14] ^ s[15]) != 43) return 0;
    if ((s[15] ^ s[16]) != 28) return 0;
    if ((s[16] ^ s[17]) != 13) return 0;
    if ((s[17] ^ s[18]) != 58) return 0;
    if ((s[18] ^ s[19]) != 62) return 0;
    if ((s[19] ^ s[20]) != 13) return 0;
    if ((s[20] ^ s[21]) != 11) return 0;
    if ((s[21] ^ s[22]) != 2) return 0;
    if ((s[22] ^ s[23]) != 7) return 0;
    if ((s[23] ^ s[24]) != 16) return 0;
    if ((s[24] ^ s[25]) != 19) return 0;
    if ((s[25] ^ s[26]) != 28) return 0;
    return 1;
}
int main(void) {
    char in[128];
    printf("Flag: ");
    if (!fgets(in, sizeof in, stdin)) return 1;
    in[strcspn(in, "\n")] = 0;
    if (strlen(in) != 27) { puts("Nope (length)."); return 1; }
    puts(check((unsigned char *)in) ? "Correct!" : "Nope.");
    return 0;
}
```
<!-- END lab-source public/04/04_constraints.c -->

<!-- BEGIN demo-code s04 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s04_constraints.py`_

```python
"""04 Constraint solving: turn every `if (... != value) return 0;` into a z3 equation and solve."""
import re
from common import pub, run, step, show, done, find_flag
from z3 import BitVec, Solver, sat

src = pub("04", "04_constraints.c").read_text()       # in a real challenge: copy these lines from the decompiler
checks = re.findall(r"if \((.+?) != (\d+)\) return 0;", src)
n = int(re.search(r"strlen\(in\) != (\d+)", src).group(1))
show("constraints", len(checks))
show("first one", f"{checks[0][0]} == {checks[0][1]}")
s = [BitVec(f"s{i}", 16) for i in range(n)]            # 16 bits so sums/products don't wrap
solver = Solver()
for c in s:
    solver.add(c >= 32, c <= 126)                      # printable characters
for expr, val in checks:
    solver.add(eval(re.sub(r"s\[(\d+)\]", r"s[\1]", expr)) == int(val))
step("Solve")
assert solver.check() == sat
m = solver.model()
flag = "".join(chr(m[c].as_long()) for c in s)
show("solution", flag)
show("crackme says", run(pub("04"), flag + "\n").strip())
done(find_flag(flag))
```
<!-- END demo-code s04 -->

Output of the verified run:

<!-- BEGIN demo-output s04 -->
```text
$ python3 solves/s04_constraints.py
constraints: 52
    first one: 6 * s[5] + 4 * s[9] - 9 * s[13] == 137
[*] Solve
    solution: FLAG{let_z3_do_the_algebra}
    crackme says: Flag: Correct!
[+] FLAG: FLAG{let_z3_do_the_algebra}
```
<!-- END demo-output s04 -->

**Why it works:** each line becomes one z3 equation; together they pin down every character, and z3 finds that assignment in under a second.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s04 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s04_constraints.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 04 Constraint solving from a Kali terminal: grep the conditions out of the decompiled check and feed them to z3.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/04
n=$(grep -oP 'strlen\(in\) != \K[0-9]+' 04_constraints.c)
grep -c 'return 0;' 04_constraints.c | xargs echo "[*] constraints:"
grep -oP 'if \(\K.+(?=\) return 0;)' 04_constraints.c | sed 's/ != / == /' > /tmp/r04.txt
head -2 /tmp/r04.txt
flag=$(python3 - "$n" <<'PY'
import sys
from z3 import BitVec, Solver
n = int(sys.argv[1])
s = [BitVec(f"s{i}", 16) for i in range(n)]
z = Solver()
z.add(*[c >= 32 for c in s], *[c <= 126 for c in s])
for line in open("/tmp/r04.txt"):
    z.add(eval(line))
z.check()
m = z.model()
print("".join(chr(m[c].as_long()) for c in s))
PY
)
echo "$flag" | ./crackme
echo "[+] FLAG: $flag"
```
<!-- END demo-kali s04 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s04 -->
```text
$ bash solves/s04_constraints.sh
[*] constraints: 58
5 * s[0] + 2 * s[1] - 8 * s[22] == -306
1 * s[9] + 3 * s[23] - 6 * s[3] == -10
Flag: Correct!
[+] FLAG: FLAG{let_z3_do_the_algebra}
```
<!-- END demo-kali-output s04 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- 8-bit variables for sums that exceed 255 (false wrap-around).
- Copying a condition with the wrong sign or index.
- Not constraining to printable characters (valid but unreadable answers).

### Advanced techniques and variations

- Constraints with loops: unroll them in Python.
- Hash-like checks are not solvable this way (by design).
- Use `Optimize()` to prefer readable solutions.

## Quick reference

| Clue / situation | First action |
|---|---|
| Many equations on input chars | z3 BitVec + Solver |
| unsat | One translation is wrong |
