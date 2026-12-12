# PWN scripts

Need `pwntools` (`pip install pwntools`) and binutils (`objdump`). Tested by `python3 challenges/shared/scripts/tests/run_tests.py` against the lab binaries (see [TEST_RESULTS.md](../../shared/scripts/tests/TEST_RESULTS.md)).

## Pick the right script
| Your task | Script | Command |
|---|---|---|
| First look: protections, dangerous calls, win(), gadgets, which technique | `pwn_triage.py` | `python3 pwn_triage.py ./chall` (`--libc libc.so.6` for offsets) |
| How many bytes until the return address? (no running) | `find_offset.py` | `python3 find_offset.py ./chall --func vuln` |
| Same, but confirm with a real crash | `find_offset.py --cyclic` | `ulimit -c unlimited; python3 find_offset.py ./chall --cyclic` |
| Start writing the exploit (local / GDB / REMOTE) | `exploit_template.py` | `python3 exploit_template.py ./chall --host H --port P > exploit.py` |
| Identify the file type first | shared `file_triage.py` | `python3 challenges/shared/scripts/file_triage.py ./chall` |
| Find the flag in program output / memory dump | shared `flag_search.py` | `python3 challenges/shared/scripts/flag_search.py out.bin` |

Typical order: `pwn_triage.py` → `find_offset.py` → `exploit_template.py` → fill in the payload from the matching type guide.

## Scripts
| Script | What it does | Limitations |
|---|---|---|
| [`pwn_triage.py`](pwn_triage.py) | checksec, imported dangerous functions, win/flag/shell symbols, `/bin/sh`, simple gadgets, suggested technique + guide link | Reads the file only; static binaries: imports are meaningless (it says so) |
| [`find_offset.py`](find_offset.py) | Static offset from `lea reg,[rbp-X]` before the input call; dynamic offset from a cyclic pattern and the core dump | Static mode needs a frame pointer and a symbol name; dynamic mode runs the binary and needs core dumps |
| [`exploit_template.py`](exploit_template.py) | pwntools skeleton with LOCAL/GDB/REMOTE switch and send/receive helpers | Payload is yours to write |

## Local lab
[`lab/`](lab/): 21 vulnerable C programs (`src/`: stack, format string, ROP, heap, mitigation bypasses, seccomp, SROP, ret2dlresolve, race), compiled by `build.py` with the right protections, exploited by `solves/` (verified: [lab/RESULTS.md](lab/RESULTS.md)). Practice: [lab/EXERCISES.md](lab/EXERCISES.md).

**Kali terminal solutions:** each lab challenge also has `lab/solves/sNN_*.sh`, the same solve with standard Kali tools; `python3 lab/run_all.py --kali-only` runs just those. They appear in each type guide under *Kali terminal solution*.
