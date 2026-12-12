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
