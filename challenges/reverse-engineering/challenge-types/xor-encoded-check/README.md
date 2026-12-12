# XOR-encoded checks

> **Category:** Reverse Engineering · Static analysis · **Difficulty:** Beginner · **Owner:** P1 · **Lab demo:** `solves/s02_xor_check.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Static string analysis (hard-coded passwords)](../static-string-analysis/README.md) · [Algorithm reversing (invertible transforms)](../algorithm-reversing/README.md)
> **Practice first:** exercise R02 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** The program XORs your input with a key and compares the result with a stored array.
- **Objective:** XOR the stored array with the key to get the expected input (the flag).
- **Concepts:** XOR is its own inverse; data arrays in .rodata/.data.
- **Typical difficulty:** Beginner.

## Recognition

- Decompiler shows `in[i] ^ key[i % n] == expected[i]`.
- A byte array with no readable text next to a short key string.
- Length check before the loop (`strlen(in) != 28`).

## Prerequisites

- `a ^ k == e` ⇔ `a == e ^ k`.
- Reading bytes from a binary at a symbol/address (pwntools `ELF.read`, Ghidra *Copy special → Python byte string*).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Ghidra / IDA Free / Binary Ninja | Decompile to C-like code; rename variables as you understand them | Ghidra: *File → Import*, then *Window → Decompile* |
| Python + pwntools ELF | Read data arrays from the binary by symbol | `ELF('./crackme').read(elf.sym.expected, 64)` |
| objdump | Disassembly from the shell; find calls and constants | `objdump -d -M intel ./crackme \| less` |
| CyberChef | XOR with a key, quick check | *From Hex → XOR (key, UTF8)* |

### Scripts and automation

- `challenges/reverse-engineering/scripts/re_triage.py <file>` (format, stripped, packer, interesting imports/strings, which guide)
- `challenges/cryptography/scripts/xor_breaker.py known` if the key is unknown but the flag prefix is known

## Solving workflow

1. Find the comparison loop in the decompiler.
2. Copy the expected array and the key (symbol names or addresses).
3. Compute `expected[i] ^ key[i % len(key)]`.
4. Check the result with the binary.

**If that fails:**
- Key derived at runtime (from time, a hash): read it in gdb at the XOR instruction.
- Unknown key but known prefix `FLAG{`: key bytes = expected ⊕ `FLAG{`.

## Worked example (verified in the local lab)

`in[i] ^ key[i % 4]` must equal a stored `expected[]` array; both are in `.rodata` with symbol names.

Challenge files (`public/02/`): `crackme`

<!-- BEGIN demo-code s02 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s02_xor_check.py`_

```python
"""02 XOR check: read `expected` and `key` from the binary's data and XOR them back."""
from common import pub, step, show, done
from pwn import ELF, context

context.log_level = "error"
elf = ELF(str(pub("02")), checksec=False)
step("Symbols `expected` and `key` are in .rodata (decompiler: in[i] ^ key[i % 4] == expected[i])")
n = elf.symbols["expected.size"] if "expected.size" in elf.symbols else None
exp_addr, key_addr = elf.symbols["expected"], elf.symbols["key"]
show("expected @", hex(exp_addr))
show("key @", hex(key_addr))
key = elf.read(key_addr, 4)
raw = elf.read(exp_addr, 64)
show("key bytes", key)
step("in[i] = expected[i] ^ key[i % 4]; stop at the closing brace")
dec = bytes(c ^ key[i % 4] for i, c in enumerate(raw))
flag = dec[:dec.index(b"}") + 1].decode()
show("decoded", flag)
done(flag)
```
<!-- END demo-code s02 -->

Output of the verified run:

<!-- BEGIN demo-output s02 -->
```text
$ python3 solves/s02_xor_check.py
[*] Symbols `expected` and `key` are in .rodata (decompiler: in[i] ^ key[i % 4] == expected[i])
    expected @: 0x2010
    key @: 0x202c
    key bytes: b'K3y!'
[*] in[i] = expected[i] ^ key[i % 4]; stop at the closing brace
    decoded: FLAG{xor_is_its_own_inverse}
[+] FLAG: FLAG{xor_is_its_own_inverse}
```
<!-- END demo-output s02 -->

**Why it works:** XORing the stored array with the same key undoes the XOR, giving the required input.

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Copying the array with the wrong length or element size (int vs char).
- Ignoring sign-extension of `char` in the decompiler output.

### Advanced techniques and variations

- Rolling keys (`key = key * 31 + c`): emulate the loop.
- Arrays in another section or built by an initializer function.

## Quick reference

| Clue / situation | First action |
|---|---|
| `^` in the check loop | XOR the stored array with the key |
| Key unknown, prefix known | Known-plaintext XOR |
