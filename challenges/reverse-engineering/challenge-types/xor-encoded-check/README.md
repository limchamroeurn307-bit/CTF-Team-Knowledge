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

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s02 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s02_xor_check.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 02 XOR check from a Kali terminal: dump the `expected` and `key` arrays with gdb (no run needed), XOR them with perl.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/02
nm ./crackme | grep -E ' (expected|key)$'
exp=$(gdb -q -batch -ex 'x/40xb &expected' ./crackme | grep -o '0x[0-9a-f]\{2\}\b' | tr -d '\n' | sed 's/0x//g')
key=$(gdb -q -batch -ex 'x/4xb &key' ./crackme | grep -o '0x[0-9a-f]\{2\}\b' | tr -d '\n' | sed 's/0x//g')
echo "[*] key bytes: $key ($(echo $key | xxd -r -p))"
out=$(perl -e '@e = map hex, unpack "(A2)*", $ARGV[0]; @k = map hex, unpack "(A2)*", $ARGV[1];
               print join "", map chr($e[$_] ^ $k[$_ % 4]), 0..$#e' "$exp" "$key")
echo "[*] expected XOR key: $out"
flag=$(grep -ao 'FLAG{[^}]*}' <<<"$out" | head -1)
echo "$flag" | ./crackme
echo "[+] FLAG: $flag"
```
<!-- END demo-kali s02 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s02 -->
```text
$ bash solves/s02_xor_check.sh
0000000000002010 R expected
000000000000202c R key
[*] key bytes: 4b337921 (K3y!)
[*] expected XOR key: FLAG{xor_is_its_own_inverse}Ku@,	Y!
Flag: Correct!
[+] FLAG: FLAG{xor_is_its_own_inverse}

[stderr]
s02_xor_check.sh: line 10: warning: command substitution: ignored null byte in input
```
<!-- END demo-kali-output s02 -->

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
