#!/usr/bin/env bash
# 04 Constraint solving from a Kali terminal: grep the conditions out of the decompiled check and feed them to z3.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/04
n=$(grep -oP 'strlen\(in\) != \K[0-9]+' 04_constraints.c)
grep -c 'return 0;' 04_constraints.c | xargs echo "[*] constraints:"
grep -oP 'if \(\K.+(?=\) return 0;)' 04_constraints.c | sed 's/ != / == /' > /tmp/r04.txt
head -2 /tmp/r04.txt
flag=$(python3 - "$n" <<'PY'
import sys
from z3 import BitVec, Solver
n = int(sys.argv[1])
s = [BitVec(f"s{i}", 16) for i in range(n)]
z = Solver()
z.add(*[c >= 32 for c in s], *[c <= 126 for c in s])
for line in open("/tmp/r04.txt"):
    z.add(eval(line))
z.check()
m = z.model()
print("".join(chr(m[c].as_long()) for c in s))
PY
)
echo "$flag" | ./crackme
echo "[+] FLAG: $flag"
