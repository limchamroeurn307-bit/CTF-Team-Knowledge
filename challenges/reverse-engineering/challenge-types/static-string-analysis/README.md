# Static string analysis (hard-coded passwords)

> **Category:** Reverse Engineering · Static analysis · **Difficulty:** Beginner · **Owner:** P1 · **Lab demo:** `solves/s01_password.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [XOR-encoded checks](../xor-encoded-check/README.md) · [Dynamic analysis with gdb](../dynamic-analysis-gdb/README.md) · [Packed binaries (UPX and friends)](../packed-binaries/README.md)
> **Practice first:** exercise R01 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** The secret (password, key, sometimes the flag) is stored as plain text in the binary and compared with your input.
- **Objective:** Find the stored value and give it to the program (or read the flag directly).
- **Concepts:** String tables (.rodata), comparison functions (strcmp), cross-references.
- **Typical difficulty:** Beginner: the first crackme everyone solves.

## Recognition

- `strings` shows an odd word near the prompts (`hunter2_is_not_secure`).
- Imports include `strcmp`/`strncmp`.
- Small, not stripped, not packed binary.

## Prerequisites

- `.rodata` holds constant strings; code loads their address with `lea reg,[rip+X]` before `call strcmp`.
- Run unknown binaries only in a VM. Lab files are safe; competition files may not be.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| strings | Quick look at embedded text | `strings -n 6 ./crackme` |
| ltrace / strace | See library calls (strcmp args!) / syscalls without a debugger | `ltrace ./crackme <<< AAAA` |
| objdump | Disassembly from the shell; find calls and constants | `objdump -d -M intel ./crackme \| less` |
| Ghidra / IDA Free / Binary Ninja | Decompile to C-like code; rename variables as you understand them | Ghidra: *File → Import*, then *Window → Decompile* |

### Scripts and automation

- `challenges/reverse-engineering/scripts/re_triage.py <file>` (format, stripped, packer, interesting imports/strings, which guide)
- `challenges/reverse-engineering/scripts/gdb_peek.py ./bin --call strcmp --input AAAA` (stops at the program's own call, prints the arguments)

## Solving workflow

1. `strings -n 6` and look at strings near the prompts (`Password:`, `Wrong`).
2. Confirm which string is compared: decompiler (strcmp arguments) or `ltrace`.
3. Give that string as input; read the flag.
4. If the flag itself is in the strings, you're done (check it's not a decoy).

**If that fails:**
- Nothing readable → encoded/obfuscated: [XOR check](../xor-encoded-check/README.md), [algorithm](../algorithm-reversing/README.md), or [packed](../packed-binaries/README.md).
- Wide strings (UTF-16, Windows): `strings -e l`.

## Worked example (verified in the local lab)

A crackme asks for a password; the flag is stored XOR-encoded, so `strings` shows the password but not the flag.

Challenge files (`public/01/`): `crackme`

<!-- BEGIN demo-code s01 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s01_password.py`_

```python
"""01 Static strings: the password is stored in plain text; strings + the strcmp reference reveal it."""
from common import pub, run, sh, step, show, done, find_flag

b = pub("01")
step("Look at printable strings near the prompts (strings -n 6)")
cands = [s for s in sh(f"strings -n 6 {b}").splitlines() if not s.startswith((".", "_", "GCC", "GLIBC")) and " " not in s]
show("candidate strings", cands[:15])
step("Disassembly: the string compared by strcmp is the password")
asm = sh(f"objdump -d -M intel --no-show-raw-insn {b} | grep -B4 'call.*<strcmp@plt>'")
print("    " + "\n    ".join(asm.strip().splitlines()))
for pw in cands:
    out = run(b, pw + "\n")
    if find_flag(out):
        show("password", pw)
        show("program output", out)
        break
done(find_flag(out))
```
<!-- END demo-code s01 -->

Output of the verified run:

<!-- BEGIN demo-output s01 -->
```text
$ python3 solves/s01_password.py
[*] Look at printable strings near the prompts (strings -n 6)
    candidate strings: ['/lib64/ld-linux-x86-64.so.2', 'putchar', 'strcspn', 'printf', 'strcmp', 'libc.so.6', 'hunter2_is_not_secure', 'Scrt1.o', 'crtstuff.c', 'deregister_tm_clones', 'completed.0', 'frame_dummy', '01_password.c', 'putchar@GLIBC_2.2.5', 'puts@GLIBC_2.2.5']
[*] Disassembly: the string compared by strcmp is the password
    127a:	lea    rax,[rbp-0x50]
        127e:	lea    rdx,[rip+0xdb7]        # 203c <enc+0x2c>
        1285:	mov    rsi,rdx
        1288:	mov    rdi,rax
        128b:	call   1110 <strcmp@plt>
    password: hunter2_is_not_secure
    program output: Password: FLAG{strings_tell_the_password}
[+] FLAG: FLAG{strings_tell_the_password}
```
<!-- END demo-output s01 -->

**Why it works:** `strcmp` compares the input with a constant in `.rodata`; giving that constant makes the program decode and print the flag.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s01 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s01_password.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 01 Hard-coded password from a Kali terminal: strings shows candidates, ltrace shows exactly what strcmp compares.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/01
file ./crackme | cut -d, -f1-2
strings -n 8 ./crackme | grep -vE '^(GLIBC|_|\.)|GCC' | head -6
echo "[*] ltrace: the second strcmp argument is the password"
echo test | ltrace -e strcmp ./crackme 2>&1 | grep strcmp
pw=$(echo test | ltrace -e strcmp ./crackme 2>&1 | grep -oP 'strcmp\("test", "\K[^"]+')
echo "$pw" | ./crackme | tee /tmp/r01
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r01 | head -1)"
```
<!-- END demo-kali s01 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s01 -->
```text
$ bash solves/s01_password.sh
./crackme: ELF 64-bit LSB pie executable, x86-64
/lib64/ld-linux-x86-64.so.2
libc.so.6
icnhT\[]FAH\p[JCCp[GJp_N\\X@]KRPassword: 
hunter2_is_not_secure
Wrong password.
crtstuff.c
[*] ltrace: the second strcmp argument is the password
crackme->strcmp("test", "hunter2_is_not_secure") = 12
Password: FLAG{strings_tell_the_password}
[+] FLAG: FLAG{strings_tell_the_password}
```
<!-- END demo-kali-output s01 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Taking the first flag-shaped string (decoys exist).
- Missing short strings (default `strings` minimum is 4; noise vs signal).
- Forgetting the trailing newline handling (input `pw\n` vs `pw`).

### Advanced techniques and variations

- Strings built on the stack at runtime (stack strings): use [dynamic analysis](../dynamic-analysis-gdb/README.md) or FLOSS.
- Go/Rust binaries: strings are not NUL-terminated (use the decompiler's string view).

## Quick reference

| Clue / situation | First action |
|---|---|
| Password prompt + strcmp import | `strings`, `ltrace` |
| Nothing readable | XOR/packed/runtime strings |
