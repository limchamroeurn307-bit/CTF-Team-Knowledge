# Custom VMs and bytecode

> **Category:** Reverse Engineering · Obfuscation · **Difficulty:** Intermediate → Advanced · **Owner:** P1 · **Lab demo:** `solves/s14_custom_vm.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [WebAssembly (WASM)](../webassembly/README.md) · [Algorithm reversing (invertible transforms)](../algorithm-reversing/README.md) · [Constraint solving with z3](../constraint-solving-z3/README.md)
> **Practice first:** exercise R14 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** The checker is written in a made-up instruction set and interpreted by a loop in the binary. You reverse the interpreter once, then write a disassembler for the bytecode.
- **Objective:** Map each opcode to its meaning, disassemble the program, and solve it.
- **Concepts:** Fetch–decode–execute loops, dispatch tables/switches, writing small disassemblers.
- **Typical difficulty:** Intermediate → Advanced.

## Recognition

- A big `switch` inside a loop over a byte array; a `pc` variable.
- A data array of opcodes and small numbers.
- Challenge words: VM, interpreter, bytecode, emulator.

## Prerequisites

- Read a switch statement in a decompiler; jump tables in assembly.
- Python for the disassembler and solver.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Ghidra / IDA Free / Binary Ninja | Decompile to C-like code; rename variables as you understand them | Ghidra: *File → Import*, then *Window → Decompile* |
| Python | Disassembler + inverse/solver | see the worked example |
| z3 | When the VM program mixes many characters | see the z3 guide |
| Python + pwntools ELF | Read data arrays from the binary by symbol | `ELF('./crackme').read(elf.sym.expected, 64)` |

### Scripts and automation

- Start from [Constraint solving with z3](../constraint-solving-z3/README.md) if the bytecode isn't invertible step by step

## Solving workflow

1. Find the dispatch loop and list opcodes with their effects (registers, stack, input index).
2. Extract the bytecode array (symbol, or address + size from the decompiler).
3. Write a disassembler; print the program.
4. Invert it step by step, or translate it into z3 constraints.

**If that fails:**
- Trace instead of reading: instrument the interpreter (gdb breakpoint on the dispatch) and log opcodes.
- Side channel: count instructions executed per guessed character.

## Worked example (verified in the local lab)

An interpreter with six opcodes (LOAD, XOR, ADD, ROL, CMP, HALT) runs `code[]` against the input.

Challenge files (`public/14/`): `crackme`

<!-- BEGIN demo-code s14 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s14_custom_vm.py`_

```python
"""14 Custom VM: dump the bytecode array from the binary, write a disassembler for its 6 opcodes, then
invert each LOAD/XOR/ADD/ROL/CMP group."""
from elftools.elf.elffile import ELFFile
from common import pub, sh, step, show, done, find_flag

b = pub("14")
with open(b, "rb") as f:
    elf = ELFFile(f)
    sym = elf.get_section_by_name(".symtab").get_symbol_by_name("code")[0]
    addr, size = sym["st_value"], sym["st_size"]
    sec = next(s for s in elf.iter_sections() if s["sh_addr"] <= addr < s["sh_addr"] + s["sh_size"])
    code = sec.data()[addr - sec["sh_addr"]:addr - sec["sh_addr"] + size]
show("code[]", f"{size} bytes in {sec.name}")
OPS = {1: "LOAD", 2: "XOR", 3: "ADD", 4: "ROL", 5: "CMP", 0xFF: "HALT"}
prog, pc = [], 0
while pc < len(code):
    op = code[pc]
    if op == 0xFF:
        prog.append(("HALT", None)); break
    prog.append((OPS[op], code[pc + 1])); pc += 2
step("Disassembly (first two checks)")
for name, arg in prog[:10]:
    print(f"    {name:5} {arg:#04x}" if arg is not None else f"    {name}")
flag = {}
for g in range(0, len(prog) - 1, 5):
    (_, idx), (_, k), (_, a), (_, n), (_, t) = prog[g:g + 5]
    x = ((t >> n) | (t << (8 - n))) & 0xFF                # undo ROL
    flag[idx] = chr(((x - a) & 0xFF) ^ k)                 # undo ADD, XOR
flag = "".join(flag[i] for i in sorted(flag))
show("check", sh(f"echo '{flag}' | {b}").strip())
done(find_flag(flag))
```
<!-- END demo-code s14 -->

Output of the verified run:

<!-- BEGIN demo-output s14 -->
```text
$ python3 solves/s14_custom_vm.py
code[]: 371 bytes in .rodata
[*] Disassembly (first two checks)
    LOAD  0x03
    XOR   0xe3
    ADD   0x8f
    ROL   0x01
    CMP   0x66
    LOAD  0x23
    XOR   0xb8
    ADD   0xac
    ROL   0x01
    CMP   0x03
    check: Flag: Correct!
[+] FLAG: FLAG{write_a_disassembler_for_the_vm}
```
<!-- END demo-output s14 -->

**Why it works:** each character goes through LOAD i, XOR k, ADD a, ROL n, CMP t; running the operations backwards (ROR, subtract, XOR) gives it.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s14 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s14_custom_vm.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 14 Custom VM from a Kali terminal: nm -S finds code[] (address, size), objdump -s dumps .rodata, xxd turns it
# into bytes, awk disassembles groups of LOAD/XOR/ADD/ROL/CMP and inverts them.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=14; cd ../public/$N
read -r addr size < <(nm -S crackme | awk '$4=="code"{print $1, $2}')
read -r sec_addr sec_off < <(readelf -SW crackme | awk '$2==".rodata"{print $4, $5}')
off=$(( 0x$addr - 0x$sec_addr + 0x$sec_off ))
echo "[*] code[] at 0x$addr, $(( 0x$size )) bytes (file offset $off)"
dd if=crackme bs=1 skip=$off count=$(( 0x$size )) status=none | xxd -p -c2 > /tmp/vm.txt
head -5 /tmp/vm.txt | awk '{split("LOAD XOR ADD ROL CMP", n); op = strtonum("0x" substr($1,1,2)); printf "    %s 0x%s\n", n[op], substr($1,3,2)}'
awk 'BEGIN{FS=""} { op = strtonum("0x" substr($0,1,2)); a = strtonum("0x" substr($0,3,2))
  if (op == 1) i = a; if (op == 2) k = a; if (op == 3) d = a; if (op == 4) r = a
  if (op == 5) { x = and(or(rshift(a, r), lshift(a, 8 - r)), 255); f[i] = sprintf("%c", xor(and(x - d + 256, 255), k)); if (i > m) m = i }
} END { for (j = 0; j <= m; j++) printf "%s", f[j]; print "" }' /tmp/vm.txt | tee /tmp/r$N
./crackme <<< "$(cat /tmp/r$N)"; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
```
<!-- END demo-kali s14 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s14 -->
```text
$ bash solves/s14_custom_vm.sh
[*] code[] at 0x0000000000002020, 371 bytes (file offset 8224)
    LOAD 0x03
    XOR 0xe3
    ADD 0x8f
    ROL 0x01
    CMP 0x66
FLAG{write_a_disassembler_for_the_vm}
Flag: Correct!

[+] FLAG: FLAG{write_a_disassembler_for_the_vm}
```
<!-- END demo-kali-output s14 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Assuming every opcode has one argument byte (check the decoder).
- Forgetting `& 0xFF` on 8-bit arithmetic.

### Advanced techniques and variations

- VMs with stacks, registers and branches: write an emulator, then symbolic execution over the emulator.
- Commercial protectors (VMProtect, Themida) are the industrial version.

## Quick reference

| Clue / situation | First action |
|---|---|
| `switch(op)` in a loop | Write a disassembler |
| Bytecode mixes characters | z3 |
