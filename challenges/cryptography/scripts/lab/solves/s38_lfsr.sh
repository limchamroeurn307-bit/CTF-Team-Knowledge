#!/usr/bin/env bash
# 38 LFSR keystream: XOR the known PEM header to get 168 keystream bits, Berlekamp-Massey (python3) finds
# the 32-bit LFSR and writes the full keystream, xortool-xor applies it.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
P=../public/38
python3 - $P/flag.pem.enc <<'PY'
import sys
ct = open(sys.argv[1], "rb").read()
ks = bytes(a ^ b for a, b in zip(ct, b"-----BEGIN FLAG-----\n"))
s = [(x >> j) & 1 for x in ks for j in range(8)]                  # LSB-first
c, b, L, m = [1] + [0] * len(s), [1] + [0] * len(s), 0, -1       # Berlekamp-Massey
for n in range(len(s)):
    d = s[n]
    for i in range(1, L + 1): d ^= c[i] & s[n - i]
    if d:
        t = c[:]
        for i in range(n - m, len(s) + 1): c[i] ^= b[i - n + m]
        if 2 * L <= n: L, m, b = n + 1 - L, n, t
print(f"    {len(s)} known bits, linear complexity {L}", file=sys.stderr)
while len(s) < 8 * len(ct):
    s.append(sum(c[i] & s[-i] for i in range(1, L + 1)) & 1)
open("/tmp/ks38.bin", "wb").write(bytes(sum(s[8 * i + j] << j for j in range(8)) for i in range(len(ct))))
PY
xortool-xor -f $P/flag.pem.enc -f /tmp/ks38.bin -n | tee /tmp/pt.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
