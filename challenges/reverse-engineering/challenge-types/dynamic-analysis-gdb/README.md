# Dynamic analysis with gdb

> **Category:** Reverse Engineering · Dynamic analysis · **Difficulty:** Beginner → Intermediate · **Owner:** P1 · **Lab demo:** `solves/s08_runtime.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Anti-debugging](../anti-debugging/README.md) · [Static string analysis (hard-coded passwords)](../static-string-analysis/README.md) · [Algorithm reversing (invertible transforms)](../algorithm-reversing/README.md)
> **Practice first:** exercise R08 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Instead of understanding every instruction, run the program and read the secret when it is in memory (at a comparison, after decoding).
- **Objective:** Stop at the right moment and read registers/memory.
- **Concepts:** Breakpoints, calling convention (rdi, rsi, rdx = args 1–3), PIE base under gdb, stripped binaries.
- **Typical difficulty:** Beginner to Intermediate.

## Recognition

- The expected value is computed at runtime (no readable constant), but compared with your input via strcmp/memcmp.
- Stripped binary where static reading is slow.
- Complex decoding you'd rather not reimplement.

## Prerequisites

- x86-64 System V: arguments in rdi, rsi, rdx, rcx, r8, r9.
- gdb loads PIE binaries at 0x555555554000 (ASLR off in gdb).
- `break memcmp` may stop inside the dynamic loader first; break on the program's own `call` instruction instead.
- Run unknown binaries only in a VM. Lab files are safe; competition files may not be.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| gdb (+ pwndbg/GEF) | Run with breakpoints, inspect registers and memory | `gdb ./crackme` → `break *ADDR` → `run` → `x/s $rsi` |
| ltrace / strace | See library calls (strcmp args!) / syscalls without a debugger | `ltrace ./crackme <<< AAAA` |
| strace | System calls (files opened, reads) | `strace -f ./crackme` |
| Frida | Hook functions without a debugger | `frida-trace -i memcmp ./crackme` |

### Scripts and automation

- `challenges/reverse-engineering/scripts/gdb_peek.py ./bin --call strcmp --input AAAA` (stops at the program's own call, prints the arguments)
- `challenges/reverse-engineering/scripts/re_triage.py <file>` (format, stripped, packer, interesting imports/strings, which guide)

## Solving workflow

1. Find what blocks you from the comparison (length check, format check) and satisfy it.
2. Find the comparison call site (`objdump -d | grep -n 'call.*memcmp'`).
3. Break there, run with your input, print `x/s $rsi` (or `x/32xb $rsi`).
4. Use the printed value as input; confirm.

**If that fails:**
- `ltrace ./crackme` shows strcmp/memcmp arguments with no debugger at all.
- Comparison byte by byte in a loop: break inside the loop and print the expected byte each time (or script gdb with Python).

## Worked example (verified in the local lab)

A stripped binary builds the expected value at runtime by XORing two arrays, then compares with `memcmp`.

Challenge files (`public/08/`): `crackme`

<!-- BEGIN demo-code s08 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s08_runtime.py`_

```python
"""08 Dynamic analysis: stripped binary builds the expected value at runtime; break on memcmp and read it."""
from common import pub, sh, step, show, done, find_flag, gdb_arg_at_call

b = pub("08")
step("Stripped: no main symbol. strings shows nothing useful; the import list shows memcmp")
show("dynamic symbols", sh(f"objdump -T {b} | grep -o '\\(memcmp\\|strlen\\|fgets\\|puts\\|printf\\)' | sort -u").split())
step("Input must have the right length to reach memcmp: find the `cmp rax, N` after strlen")
asm = sh(f"objdump -d -M intel --no-show-raw-insn {b}")
import re
n = int(re.search(r"call +[0-9a-f]+ <strlen@plt>\n.*cmp +rax,(0x[0-9a-f]+)", asm).group(1), 16)
show("required length", n)
step("gdb: break on the program's call to memcmp (a plain `break memcmp` also stops inside the loader), print rsi")
gdbout = gdb_arg_at_call(b, "memcmp", "A" * n)
line = next((l for l in gdbout.splitlines() if "FLAG{" in l), gdbout[-300:])
show("gdb", line.strip())
done(find_flag(line))
```
<!-- END demo-code s08 -->

Output of the verified run:

<!-- BEGIN demo-output s08 -->
```text
$ python3 solves/s08_runtime.py
[*] Stripped: no main symbol. strings shows nothing useful; the import list shows memcmp
    dynamic symbols: ['fgets', 'memcmp', 'printf', 'puts', 'strlen']
[*] Input must have the right length to reach memcmp: find the `cmp rax, N` after strlen
    required length: 32
[*] gdb: break on the program's call to memcmp (a plain `break memcmp` also stops inside the loader), print rsi
    call memcmp@plt at offset 0x1306 -> breakpoint *0x555555555306
    gdb: 0x7fffffff9910:	"FLAG{breakpoints_see_everything}"
[+] FLAG: FLAG{breakpoints_see_everything}
```
<!-- END demo-output s08 -->

**Why it works:** at the call, rsi points to the runtime-built expected value. A plain `break memcmp` stopped inside the loader in our first attempt, so the solve breaks on the program's own call instruction (PIE base + offset).

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s08 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s08_runtime.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 08 Runtime value from a Kali terminal: find the required length, then let ltrace print memcmp's arguments.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/08
file ./crackme | grep -o 'stripped' || true
n=$(( $(objdump -d -M intel ./crackme | grep -A1 'call.*<strlen@plt>' | grep -oP 'cmp\s+rax,\K0x[0-9a-f]+') ))
echo "[*] input length checked against $n"
python3 -c "print('A' * $n)" | ltrace -e memcmp ./crackme 2>&1 | grep memcmp     # ltrace shows only pointers for memcmp
off=$(objdump -d ./crackme | grep -oP '^\s*\K[0-9a-f]+(?=:.*call.*<memcmp@plt>)')
echo "[*] call memcmp@plt at offset 0x$off; gdb loads PIE binaries at 0x555555554000"
python3 -c "print('A' * $n)" > /tmp/r08.in
gdb -q -batch -ex "break *(0x555555554000 + 0x$off)" -ex 'run < /tmp/r08.in' -ex 'x/s $rsi' ./crackme 2>&1 | grep -a 'FLAG' | tee /tmp/r08
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r08 | head -1)"
```
<!-- END demo-kali s08 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s08 -->
```text
$ bash solves/s08_runtime.sh
stripped
[*] input length checked against 32
crackme->memcmp(0x7ffecbeba470, 0x7ffecbeba4f0, 32, 0x7ffecbeba4f0) = 0xfffffffb
[*] call memcmp@plt at offset 0x1306; gdb loads PIE binaries at 0x555555554000
0x7fffffff9910:	"FLAG{breakpoints_see_everything}"
[+] FLAG: FLAG{breakpoints_see_everything}
```
<!-- END demo-kali-output s08 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Wrong input length: the comparison is never reached.
- Breaking on the libc symbol and reading the loader's arguments.
- Forgetting the PIE base when using offsets from objdump.

### Advanced techniques and variations

- gdb Python scripting for many breakpoints; `watch` on memory.
- Record & replay (`rr`) to step backwards.
- Emulation with unicorn/qiling for foreign architectures.

## Quick reference

| Clue / situation | First action |
|---|---|
| Expected value only at runtime | Break at the compare call, `x/s $rsi` |
| Stripped | Find call sites with objdump/ltrace |
