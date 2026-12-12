# Anti-debugging

> **Category:** Reverse Engineering · Dynamic analysis · **Difficulty:** Intermediate · **Owner:** P1 · **Lab demo:** `solves/s06_antidebug.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Dynamic analysis with gdb](../dynamic-analysis-gdb/README.md) · [Packed binaries (UPX and friends)](../packed-binaries/README.md)
> **Practice first:** exercise R06 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** The program detects a debugger (ptrace, timing, /proc/self/status TracerPid, IsDebuggerPresent) and changes behaviour (exit, fake flag).
- **Objective:** Neutralise the check, then analyse normally.
- **Concepts:** ptrace(PTRACE_TRACEME) fails when already traced; patching jumps; return-value faking.
- **Typical difficulty:** Intermediate.

## Recognition

- `Debugger detected` (or a different/fake flag) only under gdb.
- Imports: `ptrace`, `IsDebuggerPresent`, `CheckRemoteDebuggerPresent`; reads of `/proc/self/status`.
- `rdtsc`/`clock_gettime` pairs (timing checks).

## Prerequisites

- A process can be ptraced by only one tracer: `PTRACE_TRACEME` returns −1 under gdb.
- Conditional jumps (`jne`/`je`) decide the path; patching one byte changes it.
- Run unknown binaries only in a VM. Lab files are safe; competition files may not be.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| gdb (+ pwndbg/GEF) | Run with breakpoints, inspect registers and memory | `gdb ./crackme` → `break *ADDR` → `run` → `x/s $rsi` |
| pwntools `ELF.asm` / Ghidra patch | Patch an instruction and save a copy | `elf.asm(addr, 'jmp 0x1284'); elf.save('patched')` |
| LD_PRELOAD shim | Replace `ptrace` with a function returning 0 | `gcc -shared -fPIC -o p.so p.c; LD_PRELOAD=./p.so ./crackme` |
| gdb `return`/`set $rax` | Fake the return value at runtime | `catch syscall ptrace` → `set $rax=0` |

### Scripts and automation

- `challenges/reverse-engineering/scripts/re_triage.py <file>` (format, stripped, packer, interesting imports/strings, which guide) (flags ptrace/IsDebuggerPresent imports)
- `challenges/reverse-engineering/scripts/gdb_peek.py ./bin --call strcmp --input AAAA` (stops at the program's own call, prints the arguments)

## Solving workflow

1. Confirm the detection (behaviour differs under gdb/strace).
2. Find the check: xrefs to ptrace / the message string.
3. Pick a bypass: patch the jump in a copy, LD_PRELOAD a fake ptrace, or change the return value in gdb.
4. Continue with normal [dynamic analysis](../dynamic-analysis-gdb/README.md).

**If that fails:**
- Several checks: patch each, or hook at the syscall level.
- Static solve: if the flag is only decoded, decode it yourself from the data.

## Worked example (verified in the local lab)

The crackme calls `ptrace(PTRACE_TRACEME)` and quits under a debugger; otherwise it decodes the flag into memory and compares it with your input via `strcmp`.

Challenge files (`public/06/`): `crackme`, `crackme.patched`

<!-- BEGIN demo-code s06 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s06_antidebug.py`_

```python
"""06 Anti-debugging: patch the ptrace() check, then read the decoded flag from strcmp's argument in gdb."""
import re
import shutil
from common import pub, sh, step, show, done, find_flag, LAB, gdb_arg_at_call
from pwn import ELF, context

context.log_level = "error"
orig = pub("06")
step("Under gdb the program refuses to run:")
print("    " + sh(f"cd {orig.parent} && echo X | gdb -q -batch -ex run {orig} 2>&1 | grep -i debugger").strip())
step("Find the check: call ptrace, compare the result with -1, jump")
asm = sh(f"objdump -d -M intel --no-show-raw-insn {orig}")
main = asm.split("<main>:")[1].split("\n\n")[0]
lines = main.splitlines()
i = next(k for k, l in enumerate(lines) if "<ptrace@plt>" in l)
print("    " + "\n    ".join(l.strip() for l in lines[i:i + 3]))
jmp = next(l for l in lines[i:i + 4] if re.search(r"\tj(ne|nz)", l))
addr = int(jmp.split(":")[0], 16)
step(f"Patch the conditional jump at {hex(addr)} into an unconditional one (jne -> jmp): always take the 'not traced' path")
patched = LAB / "public" / "06" / "crackme.patched"
elf = ELF(str(orig), checksec=False)
target = int(re.search(r"j(?:ne|nz) +([0-9a-f]+)", jmp).group(1), 16)
elf.asm(addr, f"jmp {hex(target)}")
elf.save(str(patched))
patched.chmod(0o755)
step("Run the patched copy in gdb, break on strcmp, print its second argument (rsi = the decoded flag)")
gdbout = gdb_arg_at_call(patched, "strcmp", "AAAA")
line = next((l for l in gdbout.splitlines() if "FLAG{" in l), "")
show("gdb", line.strip())
done(find_flag(line))
```
<!-- END demo-code s06 -->

Output of the verified run:

<!-- BEGIN demo-output s06 -->
```text
$ python3 solves/s06_antidebug.py
[*] Under gdb the program refuses to run:
    Debugger detected. Bye.
[*] Find the check: call ptrace, compare the result with -1, jump
    1260:	call   1130 <ptrace@plt>
    1265:	cmp    rax,0xffffffffffffffff
    1269:	jne    1284 <main+0x5b>
[*] Patch the conditional jump at 0x1269 into an unconditional one (jne -> jmp): always take the 'not traced' path
[*] Run the patched copy in gdb, break on strcmp, print its second argument (rsi = the decoded flag)
    call strcmp@plt at offset 0x133b -> breakpoint *0x55555555533b
    gdb: 0x7fffffff9900:	"FLAG{ptrace_says_nobody_is_watching}"
[+] FLAG: FLAG{ptrace_says_nobody_is_watching}
```
<!-- END demo-output s06 -->

**Why it works:** replacing `jne` with `jmp` always takes the 'not traced' path, so the patched copy runs under gdb and the decoded flag is visible as strcmp's second argument.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s06 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s06_antidebug.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 06 Anti-debugging from a Kali terminal: see the check fail under ltrace, patch jne->jmp with dd,
# then read strcmp's second argument with ltrace on the patched copy.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/06
echo AAAA | ltrace ./crackme 2>&1 | grep -E 'ptrace|Debugger' | head -2
line=$(objdump -d -M intel ./crackme | grep -A2 'call.*<ptrace@plt>' | grep -E '\sjne\s')
echo "[*] check: $line"
off=$(( 0x$(awk -F: '{gsub(/ /,"",$1); print $1}' <<<"$line") ))
byte=$(xxd -s $off -l 1 -p ./crackme)
echo "[*] byte at file offset $off = $byte (75 = short jne); patch to eb (short jmp)"
cp ./crackme /tmp/r06.patched
printf '\xeb' | dd of=/tmp/r06.patched bs=1 seek=$off conv=notrunc status=none
echo AAAA | ltrace -s 64 -e strcmp /tmp/r06.patched 2>&1 | grep strcmp | tee /tmp/r06
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r06 | head -1)"
```
<!-- END demo-kali s06 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s06 -->
```text
$ bash solves/s06_antidebug.sh
ptrace(0, 0, 0, 0)                               = -1
puts("Debugger detected. Bye.")                  = 24
[*] check:     1269:	75 19                	jne    1284 <main+0x5b>
[*] byte at file offset 4713 = 75 (75 = short jne); patch to eb (short jmp)
r06.patched->strcmp("AAAA", "FLAG{ptrace_says_nobody_is_watching}") = -5
[+] FLAG: FLAG{ptrace_says_nobody_is_watching}
```
<!-- END demo-kali-output s06 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Patching the original file (keep a copy).
- Patching the wrong branch direction.
- Breaking on `strcmp` symbol and stopping inside the loader instead of the program.

### Advanced techniques and variations

- Self-checksumming code (patches detected): use hardware breakpoints / syscall-level hooks instead.
- Windows: PEB.BeingDebugged, NtQueryInformationProcess; ScyllaHide plugin.

## Quick reference

| Clue / situation | First action |
|---|---|
| Works normally, fails under gdb | Look for ptrace/IsDebuggerPresent |
| One check | Patch the jump in a copy |
