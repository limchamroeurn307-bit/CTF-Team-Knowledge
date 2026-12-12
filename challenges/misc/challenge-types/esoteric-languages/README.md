# Esoteric programming languages

> **Category:** Misc · Code · **Difficulty:** Beginner · **Owner:** all · **Lab demo:** `solves/s03_brainfuck.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Encoding chains (data transformation)](../encoding-chains/README.md)
> **Practice first:** exercise M03 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Programs written in deliberately strange languages (Brainfuck, Ook!, Malbolge, Whitespace, Piet, JSFuck…). Usually you just need to recognise and run them.
- **Objective:** Identify the language and run it with an interpreter.
- **Concepts:** Language fingerprints, safe interpreters.
- **Typical difficulty:** Beginner (recognition is the skill).

## Recognition

- Only `+-<>[].,` → Brainfuck; `Ook. Ook?` → Ook!; only spaces/tabs → Whitespace; only `[]()!+` → JSFuck; colourful pixel blocks → Piet; `HAI…KTHXBYE` → LOLCODE.
- Gibberish with backticks and brackets (`(=<`) → Malbolge.

## Prerequisites

- Brainfuck: tape of byte cells, `+ -` change a cell, `< >` move, `[ ]` loop while non-zero, `.` output.
- Running unknown JSFuck runs JavaScript: use a sandbox.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| dcode.fr | Identifiers for ciphers, codes, esoteric languages | *Cipher identifier* |
| tio.run | Online interpreters for hundreds of languages | pick the language, paste, run |
| npiet | Piet interpreter | `npiet image.png` |

### Scripts and automation

- `challenges/misc/scripts/esolang.py program.txt` (detects BF/Ook!/Whitespace/JSFuck; runs BF and Ook!)

## Solving workflow

1. Look at the character set and keywords; identify the language (dcode identifier helps).
2. Run it in an interpreter.
3. Output may be another layer (encoding, another esolang).

## Worked example (verified in the local lab)

`program.txt` contains only `+`, `-` and `.`: Brainfuck.

Challenge files (`public/03/`): `program.txt`

<!-- BEGIN demo-code s03 -->
_File: `challenges/misc/scripts/lab/solves/s03_brainfuck.py`_

```python
"""03 Esoteric languages: only + - < > [ ] . , -> Brainfuck. Run it in a small interpreter (no input needed)."""
from common import pub, step, show, done, find_flag

code = pub("03", "program.txt").read_text()
show("characters used", sorted(set(code) - {"\n"}))
step("Interpret: 30000 cells, pointer, loops matched with a stack")
prog = [c for c in code if c in "+-<>[].,"]
jump, stack = {}, []
for i, c in enumerate(prog):
    if c == "[":
        stack.append(i)
    elif c == "]":
        j = stack.pop()
        jump[i], jump[j] = j, i
tape, ptr, pc, out = [0] * 30000, 0, 0, []
while pc < len(prog):
    c = prog[pc]
    if c == "+": tape[ptr] = (tape[ptr] + 1) % 256
    elif c == "-": tape[ptr] = (tape[ptr] - 1) % 256
    elif c == ">": ptr += 1
    elif c == "<": ptr -= 1
    elif c == ".": out.append(chr(tape[ptr]))
    elif c == "[" and tape[ptr] == 0: pc = jump[pc]
    elif c == "]" and tape[ptr] != 0: pc = jump[pc]
    pc += 1
text = "".join(out)
show("output", text)
done(find_flag(text))
```
<!-- END demo-code s03 -->

Output of the verified run:

<!-- BEGIN demo-output s03 -->
```text
$ python3 solves/s03_brainfuck.py
characters used: ['+', '-', '.']
[*] Interpret: 30000 cells, pointer, loops matched with a stack
    output: FLAG{plus_minus_brackets_and_dots}
[+] FLAG: FLAG{plus_minus_brackets_and_dots}
```
<!-- END demo-output s03 -->

**Why it works:** each `.` prints the current cell; the cell is moved up/down to each character code in turn.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s03 -->
_File: `challenges/misc/scripts/lab/solves/s03_brainfuck.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 03 Brainfuck from a Kali terminal: identify by the character set, run with the `beef` interpreter (apt install beef).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/03/program.txt
echo "[*] characters used: $(tr -d '\n' < $P | fold -w1 | sort -u | tr -d '\n')"
beef $P | tee /tmp/m03; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/m03 | head -1)"
```
<!-- END demo-kali s03 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s03 -->
```text
$ bash solves/s03_brainfuck.sh
[*] characters used: +-.
FLAG{plus_minus_brackets_and_dots}
[+] FLAG: FLAG{plus_minus_brackets_and_dots}
```
<!-- END demo-kali-output s03 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Trying to decode it as an encoding.
- Running JSFuck/JavaScript esolangs in your real browser profile.

### Advanced techniques and variations

- Reversing what a BF program computes (it may check input instead of printing).
- Polyglots valid in two esolangs.

## Quick reference

| Clue / situation | First action |
|---|---|
| `+-<>[].,` only | Brainfuck |
| `Ook.` | Ook! → BF |
| Whitespace only | Whitespace interpreter |
