# Rust binaries

> **Category:** Reverse Engineering · Language-specific · **Difficulty:** Intermediate · **Owner:** P1 · **Lab demo:** `solves/s10_rust_binary.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Go binaries](../go-binaries/README.md) · [Dynamic analysis with gdb](../dynamic-analysis-gdb/README.md)
> **Practice first:** exercise R10 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Rust binaries contain mangled names, heavy inlining of iterator code and long panic/location strings. The program's logic is in `crate::function` symbols; comparisons end in `bcmp`/`memcmp`.
- **Objective:** Find the crate's functions, read the length check, catch the comparison.
- **Concepts:** Rust name mangling (legacy `_ZN…E`, v0 `_R…`), slices (pointer + length), inlined iterators.
- **Typical difficulty:** Intermediate.

## Recognition

- Strings like `called \`Option::unwrap()\` on a \`None\` value`, `src/main.rs`, `/rustc/<hash>/library/`.
- Symbols starting with `_ZN` or `_R`.

## Prerequisites

- `==` on slices: compare lengths, then `bcmp(a, b, len)`.
- PIE binaries load at 0x555555554000 under gdb (ASLR off).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| nm -C / c++filt | Demangle C++ and Rust (v0) symbol names | `nm -C ./bin \| grep main` |
| rustfilt | Demangle Rust names in any text (not run here) | `cargo install rustfilt` |
| Ghidra / IDA Free / Binary Ninja | Decompile to C-like code; rename variables as you understand them | Ghidra: *File → Import*, then *Window → Decompile* |
| gdb (+ pwndbg/GEF) | Run with breakpoints, inspect registers and memory | `gdb ./crackme` → `break *ADDR` → `run` → `x/s $rsi` |

### Scripts and automation

- `challenges/reverse-engineering/scripts/re_triage.py <file>` (format, stripped, packer, interesting imports/strings, which guide)

## Solving workflow

1. `nm -C` and look for the crate's own functions (`crackme::main`).
2. Disassemble that function: constants in `cmp` give lengths; find the call to `bcmp`/`memcmp`.
3. Break at that call (not at libc's `bcmp`, which the loader also uses) and read RDI/RSI.

**If that fails:**
- Release build with everything inlined → decompile `main` and follow the data flow.
- No symbols → search for the panic strings and work backwards from their references.

## Worked example (verified in the local lab)

A Rust crackme (`--crate-name crackme`) that maps a constant array through `rotate_right` and XOR and compares it with the input.

Challenge files (`public/10/`): `crackme`

<!-- BEGIN demo-code s10 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s10_rust_binary.py`_

```python
"""10 Rust binary: demangle names (nm -C knows Rust's v0 scheme), find crackme::main, read the length check,
then break at main's own call to bcmp (the slice comparison) and read both buffers."""
import re
from common import pub, sh, step, show, done, find_flag, PIE_BASE

b = pub("10")
step("Demangled program functions (everything else is std/core)")
print("    " + sh(f"nm -C {b} | grep ' crackme::'").strip())
body = sh(f"objdump -d -M intel --no-show-raw-insn -C {b} | awk '/<crackme::main>:/,/^$/'")
cmps = re.findall(r"cmp +r[a-z]+,(0x[0-9a-f]+)", body)
n = int(max(set(cmps), key=cmps.count), 16)                 # the length constant is compared several times
call = int(re.search(r"^ *([0-9a-f]+):\s+call .*<bcmp", body, re.M).group(1), 16)
show("length compared with", n)
show("bcmp call inside crackme::main at offset", hex(call))
show("wrong length", sh(f"echo AAAA | {b}").strip())
step(f"gdb: break *{hex(PIE_BASE + call)} (PIE base under gdb + offset), print both arguments")
out = sh(f"printf '%s\\n' {'A' * n} > /tmp/re10.in && gdb -q -batch -ex 'break *{hex(PIE_BASE + call)}' -ex 'run < /tmp/re10.in' "
         f"-ex 'x/s $rdi' -ex 'x/s $rsi' {b} 2>&1")
print("    " + "\n    ".join(l for l in out.splitlines() if l.startswith("0x")))
flag = find_flag(out)
show("check", sh(f"echo '{flag}' | {b}").strip())
done(flag)
```
<!-- END demo-code s10 -->

Output of the verified run:

<!-- BEGIN demo-output s10 -->
```text
$ python3 solves/s10_rust_binary.py
[*] Demangled program functions (everything else is std/core)
    0000000000014d10 t crackme::main
    length compared with: 33
    bcmp call inside crackme::main at offset: 0x151df
    wrong length: Flag: Wrong length.
[*] gdb: break *0x5555555691df (PIE base under gdb + offset), print both arguments
    0x5555555afd70:	'A' <repeats 33 times>, "\n"
    0x5555555adae0:	"FLAG{rust_hides_behind_iterators}"
    check: Flag: Correct!
[+] FLAG: FLAG{rust_hides_behind_iterators}
```
<!-- END demo-output s10 -->

**Why it works:** the length constant appears in several `cmp` instructions; the breakpoint at `crackme::main`'s own `bcmp` call shows the computed expected bytes.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s10 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s10_rust_binary.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 10 Rust binary from a Kali terminal: nm -C demangles Rust (v0) names, objdump -C finds crackme::main's length
# check and its call to bcmp; gdb (PIE base 0x555555554000) prints both compared buffers.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=10; cd ../public/$N
nm -C crackme | grep ' crackme::'
body=$(objdump -d -M intel --no-show-raw-insn -C crackme | awk '/<crackme::main>:/,/^$/')
n=$(( $(grep -oP 'cmp\s+r[a-z]+,\K0x[0-9a-f]{1,4}\b' <<< "$body" | sort | uniq -c | sort -rn | head -1 | awk '{print $2}') ))
call=$(grep -oP '^\s*\K[0-9a-f]+(?=:\s+call.*<bcmp)' <<< "$body")
echo "[*] length $n, bcmp call at offset 0x$call"
printf 'A%.0s' $(seq $n) > /tmp/in$N; echo >> /tmp/in$N
gdb -q -batch -ex "break *(0x555555554000 + 0x$call)" -ex "run < /tmp/in$N" -ex 'x/s $rdi' -ex 'x/s $rsi' ./crackme 2>&1 | grep '^0x' | tee /tmp/r$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
```
<!-- END demo-kali s10 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s10 -->
```text
$ bash solves/s10_rust_binary.sh
0000000000014d10 t crackme::main
[*] length 33, bcmp call at offset 0x151df
0x5555555afd70:	'A' <repeats 33 times>, "\n"
0x5555555adae0:	"FLAG{rust_hides_behind_iterators}"
[+] FLAG: FLAG{rust_hides_behind_iterators}
```
<!-- END demo-kali-output s10 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- `break bcmp` stops in the dynamic loader first.
- Input of the wrong length never reaches the comparison.

### Advanced techniques and variations

- Ghidra's Rust demangler and `rust-analyzer`-style type recovery plugins.
- Async Rust: state machines in `poll` functions.

## Quick reference

| Clue / situation | First action |
|---|---|
| Panic strings / `_R…` symbols | Rust: nm -C, find crate::main |
| Slice comparison | Break at the crate's call to bcmp |
