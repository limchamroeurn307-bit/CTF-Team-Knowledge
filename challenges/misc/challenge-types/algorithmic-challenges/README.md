# Algorithmic programming challenges

> **Category:** Misc · Code · **Difficulty:** Beginner → Intermediate · **Owner:** all · **Lab demo:** `solves/s12_algorithmic_maze.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Programming challenges (scripted interaction)](../programming-challenges/README.md) · [Maths and number theory puzzles](../maths-number-theory/README.md)
> **Practice first:** exercise M12 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** A service sends puzzle instances (mazes, graphs, sequences) with a time limit. The right algorithm answers instantly; guessing or brute force runs out of time.
- **Objective:** Recognise the problem class, implement the standard algorithm, automate the rounds.
- **Concepts:** BFS/DFS, Dijkstra, dynamic programming, binary search, complexity.
- **Typical difficulty:** Beginner → Intermediate.

## Recognition

- `nc host port` with many rounds and a timer.
- Grids, graphs, 'minimum number of moves', 'how many ways'.

## Prerequisites

- Unweighted shortest path → BFS; weighted → Dijkstra; counting → DP.
- Parse the format robustly (read until a marker, not a fixed number of lines).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| pwntools `remote` | Talk to network services | `r = remote(host, port); r.recvline(); r.sendline(b'42')` |
| Python collections / heapq / networkx | Standard algorithms quickly | `deque`, `heapq`, `nx.shortest_path_length` |
| ncat + coproc | Shell-driven interaction | see the Kali solution |

### Scripts and automation

- `challenges/misc/scripts/nc_solver_template.py` (connect, parse, answer in a loop)

## Solving workflow

1. Play one round by hand to learn the format.
2. Name the problem (shortest path, knapsack, …) and its constraints.
3. Implement, test on the first instance, then loop all rounds.
4. Handle the final message (flag) and any trick round (bigger input).

**If that fails:**
- Too slow in Python → better algorithm first; then PyPy or C.
- Ambiguous rules → check with small cases against the server's answers.

## Worked example (verified in the local lab)

Service on port 61012: five random 31×31 mazes with S and E; answer the shortest path length within 3 seconds each.

Challenge files (`public/12/`): `README.txt`

<!-- BEGIN demo-code s12 -->
_File: `challenges/misc/scripts/lab/solves/s12_algorithmic_maze.py`_

```python
"""12 Algorithmic challenge: five random mazes, 3 seconds each. Shortest path in an unweighted grid = BFS."""
from collections import deque
from common import Conn, step, show, done, find_flag


def bfs(rows):
    start = next((y, x) for y, row in enumerate(rows) for x, c in enumerate(row) if c == "S")
    dist, q = {start: 0}, deque([start])
    while q:
        y, x = q.popleft()
        if rows[y][x] == "E":
            return dist[(y, x)]
        for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if rows[ny][nx] != "#" and (ny, nx) not in dist:
                dist[(ny, nx)] = dist[(y, x)] + 1; q.append((ny, nx))


c = Conn(61012)
show("banner", c.line())
last = ""
for i in range(5):
    assert c.line().startswith("MAZE")
    rows = []
    while (l := c.line()) != "END":
        rows.append(l)
    if i == 0:
        step("First maze (first 5 rows)")
        print("    " + "\n    ".join(rows[:5]))
    d = bfs(rows)
    print(f"    maze {i + 1}: {len(rows)}x{len(rows[0])}, shortest path {d}")
    c.f.read(len("length? "))
    c.send(str(d))
last = c.line()
show("server", last)
done(find_flag(last))
```
<!-- END demo-code s12 -->

Output of the verified run:

<!-- BEGIN demo-output s12 -->
```text
$ python3 solves/s12_algorithmic_maze.py
banner: Five mazes. Send the length of the shortest path from S to E. 3 seconds each.
[*] First maze (first 5 rows)
    ###############################
    #S  #       #   #             #
    ### ### ### # # ####### # #####
    #   #   #     #         # #   #
    # ### ### ########### # ### # #
    maze 1: 31x31, shortest path 80
    maze 2: 31x31, shortest path 212
    maze 3: 31x31, shortest path 92
    maze 4: 31x31, shortest path 92
    maze 5: 31x31, shortest path 204
    server: You found every way out: FLAG{breadth_first_finds_the_shortest_way}
[+] FLAG: FLAG{breadth_first_finds_the_shortest_way}
```
<!-- END demo-output s12 -->

**Why it works:** breadth-first search visits cells in order of distance, so the first time it reaches E is the shortest path; the extra openings make DFS answers wrong.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s12 -->
_File: `challenges/misc/scripts/lab/solves/s12_algorithmic_maze.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 12 Algorithmic service from a Kali terminal: ncat as a bash coprocess collects each maze into a file, a short
# python BFS answers within the time limit.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=12
coproc NC { ncat 127.0.0.1 61012; }
exec {IN}<&"${NC[0]}" {OUT}>&"${NC[1]}"
read -t 5 -r banner <&$IN; echo "$banner"
for i in 1 2 3 4 5; do
  read -t 5 -r hdr <&$IN; : > /tmp/maze$N
  while read -t 5 -r line <&$IN && [ "$line" != END ]; do echo "$line" >> /tmp/maze$N; done
  d=$(python3 -c "
import sys, collections
g = open('/tmp/maze$N').read().split('\n')[:-1]; s = next((y, x) for y, r in enumerate(g) for x, c in enumerate(r) if c == 'S')
D = {s: 0}; q = collections.deque([s])
while q:
    y, x = q.popleft()
    if g[y][x] == 'E': print(D[(y, x)]); break
    for p in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
        if g[p[0]][p[1]] != '#' and p not in D: D[p] = D[(y, x)] + 1; q.append(p)")
  echo "[*] $hdr: $(wc -l < /tmp/maze$N) rows, shortest path $d"
  read -t 5 -r -d ' ' _ <&$IN; echo "$d" >&$OUT
done
read -t 5 -r last <&$IN; echo "$last" | tee /tmp/m$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/m$N | head -1)"
```
<!-- END demo-kali s12 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s12 -->
```text
$ bash solves/s12_algorithmic_maze.sh
Five mazes. Send the length of the shortest path from S to E. 3 seconds each.
[*] MAZE 1: 31 rows, shortest path 132
[*] MAZE 2: 31 rows, shortest path 104
[*] MAZE 3: 31 rows, shortest path 116
[*] MAZE 4: 31 rows, shortest path 76
[*] MAZE 5: 31 rows, shortest path 120
You found every way out: FLAG{breadth_first_finds_the_shortest_way}
[+] FLAG: FLAG{breadth_first_finds_the_shortest_way}
```
<!-- END demo-kali-output s12 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- DFS (finds a path, not the shortest).
- Fixed-size reads that break when the format changes.

### Advanced techniques and variations

- A* with Manhattan distance for big grids.
- Last round 'hard mode' with weights or teleporters.

## Quick reference

| Clue / situation | First action |
|---|---|
| Shortest path, unweighted grid | BFS |
| Time limit per round | Automate everything |
