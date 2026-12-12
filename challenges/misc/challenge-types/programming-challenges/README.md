# Programming challenges (scripted interaction)

> **Category:** Misc · Code · **Difficulty:** Beginner → Intermediate · **Owner:** all · **Lab demo:** `solves/s04_fast_math.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Python jails (pyjail escapes)](../python-jail/README.md)
> **Practice first:** exercise M04 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** A service asks many questions with a short time limit (math, puzzles, decoding); only a script can answer in time.
- **Objective:** Automate the conversation reliably.
- **Concepts:** Sockets, line parsing, timeouts, algorithms for the puzzle part.
- **Typical difficulty:** Beginner (arithmetic) to Intermediate (algorithmic puzzles).

## Recognition

- `nc host port` and *answer 100 questions*, *you have 1 second*.
- Questions follow a pattern you can parse.

## Prerequisites

- Read until the prompt, parse with a regex, send the answer with a newline.
- Never `eval()` text from a server (it can send code).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| pwntools `remote` | Talk to network services | `r = remote(host, port); r.recvline(); r.sendline(b'42')` |
| Python `socket` | Standard-library alternative | `socket.create_connection((h, p)).makefile('rwb')` |
| nc | First manual look | `nc host port` |

### Scripts and automation

- `challenges/misc/scripts/nc_solver_template.py HOST PORT > solve.py` (question loop skeleton)

## Solving workflow

1. Connect manually once; copy a few questions and the final message.
2. Write the parser for the exact format (regex).
3. Compute answers with safe code (int arithmetic, your algorithm).
4. Loop until a flag or an error appears; print what the server says on failure.

## Worked example (verified in the local lab)

A local service asks 30 arithmetic questions with 2 seconds each.

Challenge files (`public/04/`): `README.txt`

<!-- BEGIN demo-code s04 -->
_File: `challenges/misc/scripts/lab/solves/s04_fast_math.py`_

```python
"""04 Programming challenge: a service asks 30 timed questions -> parse each line and answer with a script."""
import re
from common import Conn, step, show, done, find_flag

c = Conn(61004)
show("banner", c.line())
step("Loop: read the question, compute with integer arithmetic (no eval on untrusted input), reply")
for _ in range(30):
    q = c.line()
    a, op, b = re.match(r"Q\d+: (\d+) ([+*-]) (\d+) = \?", q).groups()
    a, b = int(a), int(b)
    ans = a + b if op == "+" else a - b if op == "-" else a * b
    c.send(str(ans))
show("last question", q)
end = c.line()
show("server", end)
done(find_flag(end))
```
<!-- END demo-code s04 -->

Output of the verified run:

<!-- BEGIN demo-output s04 -->
```text
$ python3 solves/s04_fast_math.py
banner: Answer 30 questions. You have 2 seconds for each.
[*] Loop: read the question, compute with integer arithmetic (no eval on untrusted input), reply
    last question: Q30: 818741 - 8150 = ?
    server: Well done: FLAG{scripts_answer_faster_than_humans}
[+] FLAG: FLAG{scripts_answer_faster_than_humans}
```
<!-- END demo-output s04 -->

**Why it works:** a script parses each `Qn: a op b = ?` line and replies in milliseconds.

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Reading partial lines (use line-based reading).
- Off-by-one in loop count, missing the last message.
- Integer division vs float.

### Advanced techniques and variations

- Puzzles needing algorithms (shortest path, sudoku, captcha OCR).
- Proof-of-work prefixes (`sha256(x)` starting with zeros): brute force efficiently.

## Quick reference

| Clue / situation | First action |
|---|---|
| Timed question service | Script it: regex + socket |
| Server sends expressions | Parse, never eval |
