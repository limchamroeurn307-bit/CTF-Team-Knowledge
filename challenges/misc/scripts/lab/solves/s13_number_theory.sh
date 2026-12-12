#!/usr/bin/env bash
# 13 CRT from a Kali terminal: grep pulls the (modulus, remainder) pairs, python's sympy solves the system
# (PARI/GP: `chinese([Mod(r1,m1), ...])`; SageMath: `crt(rs, ms)`).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=13; L=../public/$N/lock.txt
grep -oP 'x mod \K\d+(?= = )' $L > /tmp/mods$N; grep -oP ' = \K\d+' $L > /tmp/rems$N; paste /tmp/mods$N /tmp/rems$N
python3 -c "from sympy.ntheory.modular import crt
m = [int(l) for l in open('/tmp/mods$N')]; r = [int(l) for l in open('/tmp/rems$N')]
x = int(crt(m, r)[0]); print(x.to_bytes((x.bit_length() + 7) // 8, 'big').decode())" | tee /tmp/m$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/m$N | head -1)"
