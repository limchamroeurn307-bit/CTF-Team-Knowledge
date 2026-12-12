# Self-modifying code

> **Category:** Reverse Engineering · Obfuscation · **Difficulty:** Intermediate · **Owner:** P1 · **Lab demo:** `solves/s17_self_modifying_code.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Packed binaries (UPX and friends)](../packed-binaries/README.md) · [Dynamic analysis with gdb](../dynamic-analysis-gdb/README.md)
> **Practice first:** exercise R17 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Part of the code is stored encrypted and decrypted (written) at runtime before it runs. Static disassembly of that part is meaningless.
- **Objective:** Let the program decrypt itself, then dump and analyse the real code (or decrypt it statically).
- **Concepts:** mprotect/VirtualProtect, decryption stubs, dumping memory.
- **Typical difficulty:** Intermediate.

## Recognition

- `mprotect` with PROT_WRITE|PROT_EXEC on a code page.
- A loop XORing bytes of a function or section; disassembly with nonsense instructions.
- Odd section names (`secret`, `.enc`).

## Prerequisites

- gdb `dump binary memory file start end`.
- `objdump -D -b binary -m i386:x86-64` disassembles raw bytes.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| gdb (+ pwndbg/GEF) | Run with breakpoints, inspect registers and memory | `gdb ./crackme` → `break *ADDR` → `run` → `x/s $rsi` |
| objdump -b binary | Disassemble a memory dump | `objdump -D -b binary -m i386:x86-64 dump.bin` |
| capstone | Disassemble bytes in Python | `Cs(CS_ARCH_X86, CS_MODE_64).disasm(b, addr)` |
| Ghidra / IDA Free / Binary Ninja | Decompile to C-like code; rename variables as you understand them | Ghidra: *File → Import*, then *Window → Decompile* |

### Scripts and automation

- `challenges/reverse-engineering/scripts/gdb_peek.py ./bin --call strcmp --input AAAA` (stops at the program's own call, prints the arguments)

## Solving workflow

1. Find the decryption stub and the region it writes.
2. Break after decryption (e.g. at the call to the decrypted function).
3. Dump the region; disassemble it.
4. Alternatively copy the stub's algorithm (key, range) and decrypt statically.

**If that fails:**
- Multiple layers → repeat, or break on each `mprotect`.
- Code decrypted and re-encrypted around each call → break inside the function.

## Worked example (verified in the local lab)

`check()` sits in its own section, XOR-encrypted with 0xA7 in the file; main calls `mprotect`, decrypts it and calls it.

Challenge files (`public/17/`): `crackme`

<!-- BEGIN demo-code s17 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s17_self_modifying_code.py`_

```python
"""17 Self-modifying code: check() is encrypted in the file. Let the program decrypt it, stop at main's call to
check (gdb), dump the decrypted bytes, disassemble with capstone and read the immediate bytes it stores."""
import re
from capstone import Cs, CS_ARCH_X86, CS_MODE_64
from common import pub, sh, step, show, done, find_flag

b = pub("17")
show("check() in the file (garbage)", " | ".join(sh(f"objdump -d -M intel --no-show-raw-insn -j secret {b} | sed -n '8,10p'").split("\n")[:3]))
call = re.search(r"^ *([0-9a-f]+):\s+call +[0-9a-f]+ <check>", sh(f"objdump -d --no-show-raw-insn {b}"), re.M).group(1)
start = int(sh(f"nm {b} | awk '$3==\"__start_secret\"{{print $1}}'"), 16)
stop = int(sh(f"nm {b} | awk '$3==\"__stop_secret\"{{print $1}}'"), 16)
step(f"gdb: break at main's call to check (0x{call}) and dump {hex(start)}..{hex(stop)}")
sh(f"cd {b.parent} && echo x | gdb -q -batch -ex 'break *0x{call}' -ex run -ex 'dump binary memory /tmp/re17.bin {start} {stop}' {b}")
code = open("/tmp/re17.bin", "rb").read()
md = Cs(CS_ARCH_X86, CS_MODE_64)
ins = list(md.disasm(code, start))
for i in [x for x in ins if x.mnemonic == "mov" and "byte ptr" in x.op_str][:4]:
    print(f"    {i.address:#x}: {i.mnemonic} {i.op_str}")
flag = "".join(chr(int(m.group(1), 16)) for i in ins if i.mnemonic == "mov" and (m := re.search(r"byte ptr \[rbp - 0x[0-9a-f]+\], (0x[0-9a-f]+)", i.op_str)))
show("stored bytes", flag)
show("check", sh(f"echo '{flag}' | {b}").strip())
done(find_flag(flag))
```
<!-- END demo-code s17 -->

Output of the verified run:

<!-- BEGIN demo-output s17 -->
```text
$ python3 solves/s17_self_modifying_code.py
check() in the file (garbage): 4013c2:	push   rsp |   4013c3:	test   al,0xb9 |   4013c5:	pop    rbp
[*] gdb: break at main's call to check (0x401386) and dump 0x4013c2..0x4014aa
    0x4013e1: mov byte ptr [rbp - 0x30], 0x46
    0x4013e5: mov byte ptr [rbp - 0x2f], 0x4c
    0x4013e9: mov byte ptr [rbp - 0x2e], 0x41
    0x4013ed: mov byte ptr [rbp - 0x2d], 0x47
    stored bytes: FLAG{dump_the_code_after_it_decrypts}
    check: Flag: Correct!
[+] FLAG: FLAG{dump_the_code_after_it_decrypts}
```
<!-- END demo-output s17 -->

**Why it works:** after decryption, check() builds the expected string with one `mov BYTE PTR [rbp-X], imm` per character.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s17 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s17_self_modifying_code.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 17 Self-modifying code from a Kali terminal: objdump of check() is garbage; gdb stops at main's call to check
# (after decryption) and dumps the section; objdump -b binary disassembles the dump; the stored bytes are the flag.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=17; cd ../public/$N
objdump -d -M intel --no-show-raw-insn -j secret crackme | sed -n '7,9p'
call=$(objdump -d --no-show-raw-insn crackme | grep -oP '^\s*\K[0-9a-f]+(?=:\s+call\s+\w+ <check>)')
s=$(nm crackme | awk '$3=="__start_secret"{print $1}'); e=$(nm crackme | awk '$3=="__stop_secret"{print $1}')
echo x | gdb -q -batch -ex "break *0x$call" -ex run -ex "dump binary memory /tmp/check.bin 0x$s 0x$e" ./crackme > /dev/null 2>&1
objdump -D -b binary -m i386:x86-64 -M intel --adjust-vma=0x$s /tmp/check.bin | grep 'BYTE PTR \[rbp' | head -3
objdump -D -b binary -m i386:x86-64 -M intel /tmp/check.bin | grep -oP 'mov\s+BYTE PTR \[rbp-0x[0-9a-f]+\],\K0x[0-9a-f]+' \
  | while read -r b; do printf "\\x${b#0x}"; done | xargs -0 printf '%b\n' | tee /tmp/r$N
echo "$(cat /tmp/r$N)" | ./crackme; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
```
<!-- END demo-kali s17 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s17 -->
```text
$ bash solves/s17_self_modifying_code.sh
00000000004013c2 <check>:
  4013c2:	push   rsp
  4013c3:	test   al,0xb9
  4013e1:	c6 45 d0 46          	mov    BYTE PTR [rbp-0x30],0x46
  4013e5:	c6 45 d1 4c          	mov    BYTE PTR [rbp-0x2f],0x4c
  4013e9:	c6 45 d2 41          	mov    BYTE PTR [rbp-0x2e],0x41
FLAG{dump_the_code_after_it_decrypts}
Flag: Correct!

[+] FLAG: FLAG{dump_the_code_after_it_decrypts}
```
<!-- END demo-kali-output s17 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Setting a software breakpoint inside the region before it is decrypted (the decryption corrupts your int3 byte).
- Dumping before the decryption loop ends.

### Advanced techniques and variations

- Hardware breakpoints (`hbreak`) are safe inside self-modifying regions.
- Packers are the large-scale version: see [packed binaries](../packed-binaries/README.md).

## Quick reference

| Clue / situation | First action |
|---|---|
| mprotect + XOR loop | Break after it, dump, disassemble |
