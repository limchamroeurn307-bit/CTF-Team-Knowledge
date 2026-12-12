# Reverse engineering scripts

Tested by `python3 challenges/shared/scripts/tests/run_tests.py` against the lab crackmes (see [TEST_RESULTS.md](../../shared/scripts/tests/TEST_RESULTS.md)). `re_triage.py` and `pyc_dump.py` are standard library only; `gdb_peek.py` needs gdb + binutils.

## Pick the right script
| Your task | Script | Command |
|---|---|---|
| First look: format, stripped, packed, anti-debug imports, suspicious strings, which guide | `re_triage.py` | `python3 re_triage.py ./crackme` |
| Read what the program compares your input with (strcmp/memcmp) | `gdb_peek.py` | `python3 gdb_peek.py ./crackme --call memcmp --input "$(python3 -c 'print("A"*32)')"` |
| Inspect a `.pyc`: Python version, constants, disassembly | `pyc_dump.py` | `python3 pyc_dump.py checker.pyc --func check` |
| Many equations on the input | z3 (no script needed) | copy the conditions into z3: see [constraint solving](../challenge-types/constraint-solving-z3/README.md) |
| XOR'd data with a known prefix | crypto `xor_breaker.py known` | `python3 challenges/cryptography/scripts/xor_breaker.py known data.bin --plain 'FLAG{'` |
| What is this file? | shared `file_triage.py` | `python3 challenges/shared/scripts/file_triage.py sample` |
| Encoded strings found in the binary | shared `encoding_detector.py` | `python3 challenges/shared/scripts/encoding_detector.py 'c3RyaW5n'` |

Typical order: `re_triage.py` → decompiler → either invert (Python), solve (z3) or peek at runtime (`gdb_peek.py`).

## Scripts
| Script | What it does | Limitations |
|---|---|---|
| [`re_triage.py`](re_triage.py) | Format/arch, stripped, entropy + UPX markers, imports like strcmp/memcmp/ptrace, password-like and base64-like strings, suggested type guide | Heuristics only; never runs the file |
| [`gdb_peek.py`](gdb_peek.py) | Breaks on the program's own `call <func@plt>` (not inside the loader), handles PIE, prints rdi/rsi strings and optional hex dumps | **Runs the binary**: VM only; x86-64; static binaries need the libc-internal symbol name |
| [`pyc_dump.py`](pyc_dump.py) | Python version from the magic, nested code objects, constants, disassembly of one function | Must run under the same Python version as the .pyc |

## Local lab
[`lab/`](lab/): 21 crackmes (C, Go, Rust, Java, JavaScript, WebAssembly, a custom VM, firmware, a save file, a protocol client and a config-carrying 'implant') generated from templates in `src/` by `build.py` (flags stored only encoded), reference solves verified in [lab/RESULTS.md](lab/RESULTS.md). Practice: [lab/EXERCISES.md](lab/EXERCISES.md).

**Kali terminal solutions:** each lab challenge also has `lab/solves/sNN_*.sh`, the same solve with standard Kali tools; `python3 lab/run_all.py --kali-only` runs just those. They appear in each type guide under *Kali terminal solution*.
