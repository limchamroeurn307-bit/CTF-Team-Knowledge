# Go binaries

> **Category:** Reverse Engineering · Language-specific · **Difficulty:** Intermediate · **Owner:** P1 · **Lab demo:** `solves/s09_go_binary.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Rust binaries](../rust-binaries/README.md) · [Dynamic analysis with gdb](../dynamic-analysis-gdb/README.md)
> **Practice first:** exercise R09 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Go produces large static binaries with their own runtime, calling convention and string format. They look scary in a decompiler but keep useful symbol names (`main.*`).
- **Objective:** Find the program's own functions among thousands of runtime ones and catch the comparison at runtime.
- **Concepts:** Go register ABI (RAX, RBX, RCX… for arguments), strings as (pointer, length) without NUL, `runtime.memequal`.
- **Typical difficulty:** Intermediate (Advanced when stripped and obfuscated with garble).

## Recognition

- `file`: statically linked, `Go BuildID=`; huge size for a small program.
- Symbols `runtime.*`, `main.main`; strings section full of glued-together text.
- `go version -m ./bin` prints the Go version and module info (if Go is installed).

## Prerequisites

- Go string = pointer + length; `==` on strings compares lengths, then calls `runtime.memequal(a, b, len)`.
- Go ≥ 1.17 passes arguments in registers: RAX, RBX, RCX, RDI, RSI, R8…

## Tools

| Tool | When / why | Key command |
|---|---|---|
| nm / go tool nm | List `main.*` functions and globals with sizes | `nm -S ./bin \| grep ' main\.'` |
| Ghidra / IDA Free / Binary Ninja | Decompile to C-like code; rename variables as you understand them | Ghidra: *File → Import*, then *Window → Decompile* |
| GoReSym / Ghidra Go scripts | Recover names and types in stripped Go binaries (not run here) | `GoReSym -t -d -p ./bin` |
| gdb (+ pwndbg/GEF) | Run with breakpoints, inspect registers and memory | `gdb ./crackme` → `break *ADDR` → `run` → `x/s $rsi` |

### Scripts and automation

- `challenges/reverse-engineering/scripts/re_triage.py <file>` (format, stripped, packer, interesting imports/strings, which guide)

## Solving workflow

1. Confirm Go and check whether symbols exist (`nm | grep main.main`).
2. List `main.*` functions and data; note sizes of interesting globals.
3. Read `main.main` in a decompiler; ignore runtime calls.
4. Dynamic: break on `runtime.memequal` (conditional on the length in RCX) and read RAX/RBX.

**If that fails:**
- Stripped → GoReSym / Ghidra's Go analyzers restore function names from pclntab.
- Comparison done byte by byte → break inside main.* at the compare instruction.

## Worked example (verified in the local lab)

A Go crackme that decodes the expected flag at runtime and compares it with the trimmed input.

Challenge files (`public/09/`): `crackme`

<!-- BEGIN demo-code s09 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s09_go_binary.py`_

```python
"""09 Go binary: symbols survive (main.*), strings have no NUL terminator, and string comparison goes through
runtime.memequal(a=RAX, b=RBX, len=RCX) (Go's register ABI). Break there with an input of the right length."""
from common import pub, sh, step, show, done, find_flag

b = pub("09")
show("file", sh(f"file -b {b}").split(",")[:2])
step("Go keeps function and variable names: look at main.*")
print("    " + sh(f"nm -S {b} | grep ' main\\.' ").replace("\n", "\n    ").rstrip())
n = int(sh(f"nm -S {b} | awk '$4==\"main.enc\"{{print $2}}'"), 16)
show("len(main.enc) = expected flag length", n)
step("Strings are stored back to back without NUL bytes, so `strings` shows them glued together")
show("strings | grep Correct", sh(f"strings -n 6 {b} | grep -o '.\\{{0,10\\}}Correct!.\\{{0,10\\}}' | head -1").strip())
step(f"gdb: break runtime.memequal when RCX (length) == {n}; RAX/RBX point at the two strings")
out = sh(f"cd {b.parent} && printf '%s\\n' {'A' * n} > /tmp/re09.in && gdb -q -batch -ex 'break runtime.memequal if $rcx == {n}' "
         f"-ex 'run < /tmp/re09.in' -ex 'x/s $rax' -ex 'x/s $rbx' {b} 2>&1")
print("    " + "\n    ".join(l for l in out.splitlines() if l.startswith("0x")))
flag = find_flag(out)
show("check", sh(f"echo '{flag}' | {b}").strip())
done(flag)
```
<!-- END demo-code s09 -->

Output of the verified run:

<!-- BEGIN demo-output s09 -->
```text
$ python3 solves/s09_go_binary.py
file: ['ELF 64-bit LSB executable', ' x86-64']
[*] Go keeps function and variable names: look at main.*
    00000000005585e0 0000000000000023 D main.enc
    0000000000493980 00000000000002ad T main.main
    len(main.enc) = expected flag length: 35
[*] Strings are stored back to back without NUL bytes, so `strings` shows them glued together
    strings | grep Correct: imetls3desCorrect!GoString48
[*] gdb: break runtime.memequal when RCX (length) == 35; RAX/RBX point at the two strings
    0xc0000b8000:	'A' <repeats 35 times>, "\n"
    0xc0000b8030:	"FLAG{go_strings_have_no_null_bytes}"
    check: Flag: Correct!
[+] FLAG: FLAG{go_strings_have_no_null_bytes}
```
<!-- END demo-output s09 -->

**Why it works:** `main.enc`'s size gives the flag length; a conditional breakpoint on `runtime.memequal` (RCX == length) skips the runtime's own calls and shows the decoded flag in RBX.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s09 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s09_go_binary.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 09 Go binary from a Kali terminal: nm shows main.* (Go keeps symbols), nm -S gives the flag length,
# gdb stops in runtime.memequal (Go ABI: RAX, RBX = the two strings, RCX = length).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=09; cd ../public/$N
file -b crackme | cut -d, -f1-2
nm -S crackme | grep ' main\.'
n=$(( 0x$(nm -S crackme | awk '$4=="main.enc"{print $2}') )); echo "[*] main.enc is $n bytes"
printf 'A%.0s' $(seq $n) > /tmp/in$N; echo >> /tmp/in$N
gdb -q -batch -ex "break runtime.memequal if \$rcx == $n" -ex "run < /tmp/in$N" -ex 'x/s $rax' -ex 'x/s $rbx' ./crackme 2>&1 | grep '^0x' | tee /tmp/r$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
```
<!-- END demo-kali s09 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s09 -->
```text
$ bash solves/s09_go_binary.sh
ELF 64-bit LSB executable, x86-64
00000000005585e0 0000000000000023 D main.enc
0000000000493980 00000000000002ad T main.main
[*] main.enc is 35 bytes
0xc0000aa000:	'A' <repeats 35 times>, "\n"
0xc0000aa030:	"FLAG{go_strings_have_no_null_bytes}"
[+] FLAG: FLAG{go_strings_have_no_null_bytes}
```
<!-- END demo-kali-output s09 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Reading `strings` output as separate strings (they're glued).
- Breaking on memequal without a condition: the runtime calls it constantly.
- Assuming C calling convention (RDI, RSI) for Go functions.

### Advanced techniques and variations

- garble-obfuscated binaries: names and strings are encrypted; work dynamically.
- Goroutines: use `info threads` / `thread apply all bt` in gdb.

## Quick reference

| Clue / situation | First action |
|---|---|
| `Go BuildID` in `file` | nm main.* + break runtime.memequal |
| Stripped Go | GoReSym / Ghidra Go analysis |
