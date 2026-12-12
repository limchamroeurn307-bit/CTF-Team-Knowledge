# Symbolic execution with angr

> **Category:** Reverse Engineering · Automation · **Difficulty:** Intermediate · **Owner:** P1 · **Lab demo:** `solves/s15_symbolic_execution.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Constraint solving with z3](../constraint-solving-z3/README.md) · [Custom VMs and bytecode](../custom-vm-bytecode/README.md)
> **Practice first:** exercise R15 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** angr runs the binary with symbolic input, keeps every branch condition as a constraint, and asks a solver for an input that reaches the 'correct' output.
- **Objective:** Let angr find input that reaches the success path while avoiding failure paths.
- **Concepts:** Symbolic state, path explosion, find/avoid, hooks.
- **Typical difficulty:** Intermediate (simple crackmes) → Advanced (path explosion, hooks).

## Recognition

- Many independent checks with branches; obvious 'Correct'/'Wrong' outputs.
- Input read with fgets/scanf/read; no heavy crypto or long loops.

## Prerequisites

- Python; basic idea of constraints (see z3 guide).
- angr is a pip package (`pip install angr`, several hundred MB).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| angr | Symbolic execution engine | `p = angr.Project('./crackme', auto_load_libs=False)` |
| z3 | The solver underneath | see [z3](../constraint-solving-z3/README.md) |
| Ghidra / IDA Free / Binary Ninja | Decompile to C-like code; rename variables as you understand them | Ghidra: *File → Import*, then *Window → Decompile* |

### Scripts and automation

- Template: Project → `entry_state()` → `simulation_manager` → `explore(find=…, avoid=…)` → `found[0].posix.dumps(0)`

## Solving workflow

1. Identify success and failure outputs (or addresses).
2. Load with `auto_load_libs=False` (libc is replaced by angr's models).
3. explore(find=success, avoid=failures).
4. Print stdin of the found state; verify by running the binary.

**If that fails:**
- Path explosion → start from the check function (`blank_state(addr=…)`) with symbolic memory; hook slow functions.
- Hashes/crypto inside → angr won't invert them; reverse that part by hand.

## Worked example (verified in the local lab)

A crackme with one branch per character (plus some pair checks with an 'Almost' branch).

Challenge files (`public/15/`): `crackme`

<!-- BEGIN demo-code s15 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s15_symbolic_execution.py`_

```python
"""15 Symbolic execution with angr: stdin is symbolic; explore until the output contains 'Correct',
avoid every path that prints 'Nope'/'Almost', then ask the solver for the input."""
import logging
import angr
from common import pub, sh, step, show, done, find_flag

logging.getLogger("angr").setLevel(logging.ERROR)
b = pub("15")
show("checks in main", sh(f"objdump -d {b} | awk '/<main>:/,/^$/' | grep -c 'call.*<puts@plt>'").strip() + " puts calls (one per failure branch)")
p = angr.Project(str(b), auto_load_libs=False)
sm = p.factory.simulation_manager(p.factory.entry_state())
step("explore(find='Correct' in stdout, avoid='Nope'/'Almost')")
sm.explore(find=lambda s: b"Correct" in s.posix.dumps(1), avoid=lambda s: b"Nope" in s.posix.dumps(1) or b"Almost" in s.posix.dumps(1))
show("simulation manager", sm)
inp = sm.found[0].posix.dumps(0)
show("solved stdin", inp.rstrip(b"\0"))
flag = find_flag(inp)
show("check", sh(f"echo '{flag}' | {b}").strip())
done(flag)
```
<!-- END demo-code s15 -->

Output of the verified run:

<!-- BEGIN demo-output s15 -->
```text
$ python3 solves/s15_symbolic_execution.py
checks in main: 50 puts calls (one per failure branch)
[*] explore(find='Correct' in stdout, avoid='Nope'/'Almost')
    simulation manager: <SimulationManager with 1 found, 31 avoid>
    solved stdin: b'FLAG{let_angr_walk_every_path}'
    check: Flag: Correct!
[+] FLAG: FLAG{let_angr_walk_every_path}
```
<!-- END demo-output s15 -->

**Why it works:** each branch condition becomes a constraint on the symbolic stdin; the solver produces the one input that satisfies all of them in about 2 seconds.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s15 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s15_symbolic_execution.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 15 Symbolic execution: angr has no CLI, so this is the usual 8-line angr script run from the terminal.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=15; cd ../public/$N
python3 - <<'PY' 2>/dev/null | tee /tmp/r$N
import angr, logging
logging.getLogger("angr").setLevel(logging.ERROR)
p = angr.Project("crackme", auto_load_libs=False)
sm = p.factory.simulation_manager(p.factory.entry_state())
sm.explore(find=lambda s: b"Correct" in s.posix.dumps(1),
           avoid=lambda s: b"Nope" in s.posix.dumps(1) or b"Almost" in s.posix.dumps(1))
print(sm)
print(sm.found[0].posix.dumps(0).rstrip(b"\0").decode())
PY
./crackme <<< "$(grep -ao 'FLAG{[^}]*}' /tmp/r$N)"; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
```
<!-- END demo-kali s15 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s15 -->
```text
$ bash solves/s15_symbolic_execution.sh
<SimulationManager with 1 found, 31 avoid>
FLAG{let_angr_walk_every_path}
Flag: Correct!

[+] FLAG: FLAG{let_angr_walk_every_path}
```
<!-- END demo-kali-output s15 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Finding on an address in a different function than expected (use output strings when unsure).
- Forgetting `auto_load_libs=False` (slow, huge state space).

### Advanced techniques and variations

- Symbolic argv (`claripy.BVS` + `entry_state(args=…)`) and files.
- Hooks with `SimProcedure` for unsupported functions.

## Quick reference

| Clue / situation | First action |
|---|---|
| Many branchy checks | angr find/avoid |
| Path explosion | Start at the check function, hook the rest |
