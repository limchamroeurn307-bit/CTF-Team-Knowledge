# Packed binaries (UPX and friends)

> **Category:** Reverse Engineering · Obfuscation · **Difficulty:** Beginner → Advanced · **Owner:** P1 · **Lab demo:** `solves/s07_packed.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Static string analysis (hard-coded passwords)](../static-string-analysis/README.md) · [Anti-debugging](../anti-debugging/README.md)
> **Practice first:** exercise R07 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** The real program is compressed/encrypted inside a small unpacking stub; static analysis sees only the stub.
- **Objective:** Unpack (with the packer's tool, or by dumping memory after unpacking), then analyse.
- **Concepts:** Entropy, packer signatures, original entry point (OEP), memory dumps.
- **Typical difficulty:** Beginner (stock UPX) to Advanced (custom or modified packers).

## Recognition

- Entropy > 7.2 bits/byte; very few readable strings or imports.
- `UPX!`, `UPX0/UPX1` section names; Detect It Easy names the packer.
- Decompiler shows one odd function and garbage.

## Prerequisites

- Packers restore the original code in memory and jump to it.
- Modified UPX headers break `upx -d`: fix the magic (`UPX!`) or dump from memory.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| upx | Unpack stock UPX | `upx -d -o unpacked packed` |
| Detect It Easy (die) | Identify packer/compiler | `diec ./crackme` |
| gdb (+ pwndbg/GEF) | Run with breakpoints, inspect registers and memory | `gdb ./crackme` → `break *ADDR` → `run` → `x/s $rsi` |
| Scylla / x64dbg (Windows) | Dump and rebuild imports | OEP → *Dump* → *Fix dump* |

### Scripts and automation

- `challenges/reverse-engineering/scripts/re_triage.py <file>` (format, stripped, packer, interesting imports/strings, which guide) (entropy + UPX markers)

## Solving workflow

1. Measure entropy and look for packer markers.
2. Try the packer's own unpacker on a copy (`upx -d`).
3. If that fails: run to the OEP in a debugger (break after the unpacking loop / on the first API call) and dump memory.
4. Analyse the unpacked file with the normal workflow.

**If that fails:**
- Modified UPX: compare headers with a normal UPX file and fix the changed bytes.
- Custom packer: let it unpack itself in gdb, then `dump memory` the code region.

## Worked example (verified in the local lab)

A static binary packed with UPX `--best`: no password visible in `strings` until it is unpacked.

Challenge files (`public/07/`): `crackme`, `crackme.unpacked`

<!-- BEGIN demo-code s07 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s07_packed.py`_

```python
"""07 Packed binary: UPX hides the code and strings. Identify the packer, unpack, then analyse normally."""
from common import pub, run, sh, step, show, done, find_flag, LAB

b = pub("07")
step("Signs of packing: few readable strings, high entropy, packer marker")
show("strings mentioning UPX", [s for s in sh(f"strings {b}").splitlines() if "UPX" in s][:3])
show("useful strings in the packed file", [s for s in sh(f"strings -n 8 {b}").splitlines() if "assword" in s] or "none")
step("Unpack with the packer itself (upx -d) into a copy")
out = LAB / "public" / "07" / "crackme.unpacked"
print("    " + sh(f"upx -d -q -o {out} {b} 2>&1 | tail -2").strip().replace("\n", "\n    "))
step("Now the strcmp argument (the password) is visible, as in type 01")
asm = sh(f"objdump -d -M intel --no-show-raw-insn {out} | grep -B6 'call.*<strcmp>' | grep -o 'lea .*# [0-9a-f]*'")
show("lea before strcmp", asm.strip())
cands = [s for s in sh(f"strings -n 12 {out}").splitlines() if " " not in s and s.isascii() and "_" in s and s.islower()]
for pw in cands:
    res = run(out, pw + "\n")
    if find_flag(res):
        show("password", pw)
        show("program output", res.strip())
        break
done(find_flag(res))
```
<!-- END demo-code s07 -->

Output of the verified run:

<!-- BEGIN demo-output s07 -->
```text
$ python3 solves/s07_packed.py
[*] Signs of packing: few readable strings, high entropy, packer marker
    strings mentioning UPX: ['vUPX!', '$Info: This file is packed with the UPX executable packer http://upx.sf.net $', '$Id: UPX 4.22 Copyright (C) 1996-2024 the UPX Team. All Rights Reserved. $']
    useful strings in the packed file: [' %<Password: ']
[*] Unpack with the packer itself (upx -d) into a copy
    Unpacked 1 file.
[*] Now the strcmp argument (the password) is visible, as in type 01
    lea before strcmp: 
    password: upx_is_not_encryption
    program output: Password: FLAG{unpack_before_you_read}
[+] FLAG: FLAG{unpack_before_you_read}
```
<!-- END demo-output s07 -->

**Why it works:** `upx -d` restores the original file; after that it is an ordinary [static string](../static-string-analysis/README.md) crackme.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s07 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s07_packed.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 07 Packed binary from a Kali terminal: spot UPX, unpack a copy with upx -d, then strings + ltrace as usual.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/07
strings ./crackme | grep -m2 UPX
echo "[*] entropy is high and strings are junk until unpacked: $(strings -n 12 ./crackme | wc -l) strings of 12+ chars"
cp ./crackme /tmp/r07 && upx -q -d /tmp/r07 | tail -2
file /tmp/r07 | cut -d, -f1-2
echo "[*] static binary (no ltrace): take lowercase word-like strings from the unpacked file and try each"
for pw in $(strings -n 12 /tmp/r07 | grep -E '^[a-z]+(_[a-z]+)+$' | head -20); do
  if echo "$pw" | /tmp/r07 | grep -q FLAG; then echo "[*] password: $pw"; break; fi
done
echo "$pw" | /tmp/r07 | tee /tmp/r07.out
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r07.out | head -1)"
```
<!-- END demo-kali s07 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s07 -->
```text
$ bash solves/s07_packed.sh
vUPX!
$Info: This file is packed with the UPX executable packer http://upx.sf.net $
[*] entropy is high and strings are junk until unpacked: 43 strings of 12+ chars

Unpacked 1 file.
/tmp/r07: ELF 64-bit LSB executable, x86-64
[*] static binary (no ltrace): take lowercase word-like strings from the unpacked file and try each
[*] password: upx_is_not_encryption
Password: FLAG{unpack_before_you_read}
[+] FLAG: FLAG{unpack_before_you_read}
```
<!-- END demo-kali-output s07 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Analysing the stub for an hour.
- Running `upx -d` on the only copy.
- Assuming every high-entropy file is packed (it may just contain compressed data).

### Advanced techniques and variations

- Multi-layer packing; anti-dump tricks.
- Packed .NET (ConfuserEx): de4dot.

## Quick reference

| Clue / situation | First action |
|---|---|
| Entropy > 7.2, no strings | Packed: `upx -d` / die |
| `upx -d` fails | Fix header or dump from memory |
