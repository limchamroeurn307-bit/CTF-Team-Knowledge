# Algorithm reversing (invertible transforms)

> **Category:** Reverse Engineering · Static analysis · **Difficulty:** Beginner → Intermediate · **Owner:** P1 · **Lab demo:** `solves/s03_algorithm.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [XOR-encoded checks](../xor-encoded-check/README.md) · [Constraint solving with z3](../constraint-solving-z3/README.md)
> **Practice first:** exercise R03 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** The input goes through a chain of operations (add, XOR, rotate, reorder) and the result is compared with a constant. Each step can be undone.
- **Objective:** Write the inverse algorithm and run it on the stored result.
- **Concepts:** Inverse operations, order of operations, byte arithmetic mod 256.
- **Typical difficulty:** Beginner to Intermediate (depends on the number and type of steps).

## Recognition

- A `transform`/`encrypt` function with a loop of arithmetic on each byte.
- `memcmp(out, target, n)` after the transform.
- Operations depend on the index `i`.

## Prerequisites

- Inverses: `+k` ↔ `-k`, `^k` ↔ `^k`, `rol n` ↔ `ror n`, reverse ↔ reverse, lookup table ↔ inverse table.
- Undo the last operation first.
- Keep values in 0–255 (`& 0xFF`).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Ghidra / IDA Free / Binary Ninja | Decompile to C-like code; rename variables as you understand them | Ghidra: *File → Import*, then *Window → Decompile* |
| Python + pwntools ELF | Read data arrays from the binary by symbol | `ELF('./crackme').read(elf.sym.expected, 64)` |
| gdb (+ pwndbg/GEF) | Run with breakpoints, inspect registers and memory | `gdb ./crackme` → `break *ADDR` → `run` → `x/s $rsi` |
| Python | Write `inverse()` and test `transform(inverse(t)) == t` | see the worked example |

### Scripts and automation

- `challenges/reverse-engineering/scripts/re_triage.py <file>` (format, stripped, packer, interesting imports/strings, which guide)
- `challenges/reverse-engineering/scripts/gdb_peek.py` to check intermediate values

## Solving workflow

1. Rewrite the transform in Python from the decompiler (and test it gives the same output as the binary).
2. Write the inverse of each step, in reverse order.
3. Read the target array and its length from the binary.
4. Run the inverse; confirm with the binary.

**If that fails:**
- A step that isn't invertible (hash, AND): brute force per byte if bytes are independent, or use [z3](../constraint-solving-z3/README.md).

## Worked example (verified in the local lab)

Each character: add `3*i`, XOR `0x5A`, rotate left 1; then the whole array is reversed and compared with `target`.

Challenge files (`public/03/`): `crackme`

<!-- BEGIN demo-code s03 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s03_algorithm.py`_

```python
"""03 Algorithm reversing: invert transform() step by step (reverse order, inverse operations)."""
from common import pub, run, step, show, done, find_flag
from pwn import ELF, context

context.log_level = "error"
elf = ELF(str(pub("03")), checksec=False)
step("From the decompiler: x = (c + 3i); x ^= 0x5A; x = rol(x, 1); then the whole array is reversed")
raw = elf.read(elf.symbols["target"], 64)
step("Length check in main(): n != 31 -> take the first 31 bytes of target")
import re, subprocess
asm = subprocess.run(["objdump", "-d", "-M", "intel", "--no-show-raw-insn", str(pub("03"))], capture_output=True, text=True).stdout
n = int(re.search(r"cmp +DWORD PTR \[rbp-0x[0-9a-f]+\],(0x[0-9a-f]+)", asm.split("<main>:")[1]).group(1), 16)
show("length", n)
target = raw[:n]
tmp = target[::-1]                                   # undo the reversal
flag = ""
for i, x in enumerate(tmp):
    x = ((x >> 1) | (x << 7)) & 0xFF                 # ror 1 undoes rol 1
    x ^= 0x5A                                        # XOR undoes XOR
    flag += chr((x - 3 * i) & 0xFF)                  # subtract undoes add
show("recovered", flag)
step("Confirm with the binary")
show("crackme says", run(pub("03"), flag + "\n").strip())
done(find_flag(flag))
```
<!-- END demo-code s03 -->

Output of the verified run:

<!-- BEGIN demo-output s03 -->
```text
$ python3 solves/s03_algorithm.py
[*] From the decompiler: x = (c + 3i); x ^= 0x5A; x = rol(x, 1); then the whole array is reversed
[*] Length check in main(): n != 31 -> take the first 31 bytes of target
    length: 33
    recovered: FLAG{run_the_algorithm_backwards}
[*] Confirm with the binary
    crackme says: Flag: Correct!
[+] FLAG: FLAG{run_the_algorithm_backwards}
```
<!-- END demo-output s03 -->

**Why it works:** undoing the reversal first, then ror 1, XOR 0x5A and subtracting 3i restores each input byte.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s03 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s03_algorithm.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 03 Algorithm reversing from a Kali terminal: read the length and target bytes with objdump/gdb,
# then apply the inverse steps (python3 one-liner: Kali has no stock "inverse" tool).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/03
objdump -d -M intel ./crackme | awk '/<transform>:/,/^$/' | grep -E 'add|xor|shl|shr|or ' | head -8
n=$(( $(objdump -d -M intel ./crackme | awk '/<main>:/,/^$/' | grep -oP 'cmp\s+DWORD PTR \[rbp-0x[0-9a-f]+\],\K0x[0-9a-f]+' | head -1) ))
tgt=$(gdb -q -batch -ex "x/${n}xb &target" ./crackme | grep -o '0x[0-9a-f]\{2\}\b' | tr -d '\n' | sed 's/0x//g')
echo "[*] length $n, target $tgt"
flag=$(python3 -c "
t = bytes.fromhex('$tgt')[::-1]                                  # undo the reversal first
print(''.join(chr(((((x >> 1) | (x << 7)) & 0xFF) ^ 0x5A) - 3 * i & 0xFF) for i, x in enumerate(t)))")
echo "$flag" | ./crackme
echo "[+] FLAG: $flag"
```
<!-- END demo-kali s03 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s03 -->
```text
$ bash solves/s03_algorithm.sh
1239:	31 c0                	xor    eax,eax
    1257:	48 01 d0             	add    rax,rdx
    1267:	01 c0                	add    eax,eax
    1269:	01 c8                	add    eax,ecx
    126b:	01 d0                	add    eax,edx
    1273:	80 b5 67 ff ff ff 5a 	xor    BYTE PTR [rbp-0x99],0x5a
    128b:	c0 e8 07             	shr    al,0x7
    128e:	09 d0                	or     eax,edx
[*] length 33, target 0f15c927df25c7e9e7fbf7edfdef8bff8b9d99a5b3b9b9ab5ab3bbb7bb143a2a38
Flag: Correct!
[+] FLAG: FLAG{run_the_algorithm_backwards}
```
<!-- END demo-kali-output s03 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Inverting steps in forward order.
- Forgetting that the index used in step 1 is the position *before* the reversal.
- Signed char arithmetic in the decompiler (`(char)x`).

### Advanced techniques and variations

- Steps mixing neighbours (`out[i] = in[i] ^ in[i+1]`): invert from one end.
- Custom VMs: write a disassembler for the bytecode first.

## Quick reference

| Clue / situation | First action |
|---|---|
| Loop of + ^ rol on input | Inverse ops, reverse order |
| Non-invertible step | Brute force per byte / z3 |
