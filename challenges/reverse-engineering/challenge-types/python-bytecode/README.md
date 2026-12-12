# Python bytecode (.pyc) reversing

> **Category:** Reverse Engineering · Language-specific · **Difficulty:** Beginner → Intermediate · **Owner:** P1 · **Lab demo:** `solves/s05_bytecode.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Algorithm reversing (invertible transforms)](../algorithm-reversing/README.md)
> **Practice first:** exercise R05 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Only compiled Python (`.pyc`, or a PyInstaller executable containing .pyc files) is given; you recover the logic from bytecode.
- **Objective:** Read constants and logic; invert the check.
- **Concepts:** .pyc header (magic = Python version), marshal, `dis` disassembly, decompilers.
- **Typical difficulty:** Beginner (decompiler works) to Intermediate (new Python versions: disassembly only).

## Recognition

- File starts with 4 magic bytes ending `0d 0a`; `file` says *python … byte-compiled*.
- Windows/Linux executable with `PyInstaller`/`_MEIPASS` strings → extract with pyinstxtractor first.

## Prerequisites

- The magic number identifies the Python version; `marshal.loads` needs the same version.
- Bytecode is a stack machine: LOAD_* pushes, BINARY_OP combines, COMPARE_OP compares.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| pycdc / decompyle3 / uncompyle6 | Decompile to source (best for ≤ 3.8; partial for newer) | `pycdc checker.pyc` |
| Python `dis` | Always works with the matching version | `python3.13 -m dis`? use `dis.dis(code)` |
| pyinstxtractor | Unpack PyInstaller executables | `python pyinstxtractor.py app.exe` |
| uv / pyenv | Get the matching Python version | `uv run --python 3.11 ...` |

### Scripts and automation

- `challenges/reverse-engineering/scripts/pyc_dump.py file.pyc` (version, constants, disassembly)
- `challenges/reverse-engineering/scripts/re_triage.py <file>` (format, stripped, packer, interesting imports/strings, which guide)

## Solving workflow

1. Identify the Python version from the magic (pyc_dump.py tells you).
2. Try a decompiler; if it fails, disassemble with the matching Python.
3. Read constants (lists, strings, keys) and the check's operations.
4. Invert the check in Python (do **not** exec the untrusted module).

**If that fails:**
- Obfuscated bytecode (renamed names, marshal inside exec): dump nested code objects and repeat.
- Cython-compiled `.so`: that's native code → Ghidra.

## Worked example (verified in the local lab)

`checker.pyc` (Python 3.13) contains TARGET and KEY tuples and a `check()` comparing `ord(c) ^ KEY[i % 5] ^ (i*11 % 256)` with TARGET.

Challenge files (`public/05/`): `checker.pyc`

<!-- BEGIN demo-code s05 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s05_bytecode.py`_

```python
"""05 Python bytecode: load checker.pyc's code object, read its constants and check(), invert the check."""
import dis
import marshal
from common import pub, step, show, done, find_flag

data = pub("05", "checker.pyc").read_bytes()
step("A .pyc = 16-byte header + marshalled code object (load it with the SAME Python version)")
show("magic (Python version tag)", data[:4].hex())
code = marshal.loads(data[16:])
step("Module constants: two tuples become TARGET and KEY")
target, key = [list(c) for c in code.co_consts if isinstance(c, tuple)][:2]
show("TARGET", target)
show("KEY", key)
step("Disassemble check(): the comparison inside the generator expression")
check = next(c for c in code.co_consts if hasattr(c, "co_name") and c.co_name == "check")
inner = [c for c in check.co_consts if hasattr(c, "co_code")]
ops = [f"{i.opname} {i.argrepr}".strip() for c in (inner or [check]) for i in dis.get_instructions(c)
       if i.opname in ("BINARY_OP", "LOAD_GLOBAL", "LOAD_CONST", "COMPARE_OP", "LOAD_SMALL_INT") ]
print("    " + " | ".join(ops[:24]))
step("So: ord(c) ^ KEY[i % 5] ^ (i*11 % 256) == TARGET[i]  ->  c = TARGET[i] ^ KEY[i % 5] ^ (i*11 % 256)")
flag = "".join(chr(t ^ key[i % len(key)] ^ (i * 11 % 256)) for i, t in enumerate(target))
show("recovered", flag)
done(find_flag(flag))
```
<!-- END demo-code s05 -->

Output of the verified run:

<!-- BEGIN demo-output s05 -->
```text
$ python3 solves/s05_bytecode.py
[*] A .pyc = 16-byte header + marshalled code object (load it with the SAME Python version)
    magic (Python version tag): f30d0d0a
[*] Module constants: two tuples become TARGET and KEY
    TARGET: [65, 74, 66, 101, 94, 82, 54, 44, 62, 9, 6, 16, 244, 211, 250, 209, 226, 196, 176, 171, 175, 181, 134, 144, 110, 96, 123, 89, 69, 105, 33, 57, 27, 15, 10, 231, 230, 231, 220]
    KEY: [7, 13, 21, 3, 9]
[*] Disassemble check(): the comparison inside the generator expression
    LOAD_GLOBAL ord + NULL | LOAD_GLOBAL KEY | LOAD_GLOBAL len + NULL | LOAD_GLOBAL KEY | BINARY_OP % | BINARY_OP ^ | LOAD_CONST 11 | BINARY_OP * | LOAD_CONST 256 | BINARY_OP % | BINARY_OP ^ | LOAD_GLOBAL TARGET | COMPARE_OP ==
[*] So: ord(c) ^ KEY[i % 5] ^ (i*11 % 256) == TARGET[i]  ->  c = TARGET[i] ^ KEY[i % 5] ^ (i*11 % 256)
    recovered: FLAG{bytecode_is_just_another_language}
[+] FLAG: FLAG{bytecode_is_just_another_language}
```
<!-- END demo-output s05 -->

**Why it works:** the constants live in the code object, and the operations are visible in the disassembly; XOR is inverted by XOR.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s05 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s05_bytecode.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 05 Python bytecode from a Kali terminal: identify with file/xxd, dump with the team's pyc_dump.py
# (decompilers like pycdc/decompyle3 lag behind new Python versions), invert the check with a one-liner.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/05
file checker.pyc
xxd checker.pyc | head -1
T=../../../../../reverse-engineering/scripts/pyc_dump.py           # team script (same Python version as the .pyc)
python3 $T checker.pyc > /tmp/r05.txt; sed -n 1,4p /tmp/r05.txt
flag=$(python3 -c "
import marshal
code = marshal.loads(open('checker.pyc', 'rb').read()[16:])
target, key = [c for c in code.co_consts if isinstance(c, tuple)][:2]
print(''.join(chr(t ^ key[i % len(key)] ^ (i * 11 % 256)) for i, t in enumerate(target)))")
echo "[+] FLAG: $flag"
```
<!-- END demo-kali s05 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s05 -->
```text
$ bash solves/s05_bytecode.sh
checker.pyc: Byte-compiled Python module for CPython 3.12 or newer, timestamp-based, .py timestamp: Sat Dec 12 16:17:45 2026 UTC, .py size: 524 bytes
00000000: f30d 0d0a 0000 0000 a973 1d6b 0c02 0000  .........s.k....
magic f30d0d0a (#3571) -> Python 3.13; this interpreter: 3.13.18 (magic f30d0d0a)
code '<module>' (line 1) names=['TARGET', 'KEY', 'check', '__name__', 'print', 'input']
  consts: [(65, 74, 66, 101, 94, 82, 54, 44, 62, 9, 6, 16, 244, 211, 250, 209, 226, 196, 176, 171, 175, 181, 134, 144, 110, 96, 123, 89, 69, 105, 33, 57, 27, 15, 10, 231, 230, 231, 220), (7, 13, 21, 3, 9), '__main__', 'Flag: ', 'Correct!', 'Nope.']
  code 'check' (line 6) names=['len', 'TARGET', 'all', 'enumerate']
[+] FLAG: FLAG{bytecode_is_just_another_language}
```
<!-- END demo-kali-output s05 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Loading the .pyc with the wrong Python version (`bad marshal data`).
- Running the module to 'see what it does' (it may be hostile).
- Trusting a decompiler's output on 3.11+ without checking the disassembly.

### Advanced techniques and variations

- Patching bytecode (change a comparison, re-marshal).
- Opcode-remapped interpreters (custom Python builds): map opcodes by comparing with known code.

## Quick reference

| Clue / situation | First action |
|---|---|
| `*.pyc` | pyc_dump.py → decompile or dis |
| PyInstaller exe | pyinstxtractor first |
