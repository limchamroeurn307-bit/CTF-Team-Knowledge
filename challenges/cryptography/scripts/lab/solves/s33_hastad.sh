#!/usr/bin/env bash
# 33 Hastad broadcast: three (n, c) pairs with e = 3. CRT gives m^3 mod n1*n2*n3, which is m^3 itself.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
J=../public/33/broadcast.json
python3 - $(jq -r '.[] | .n, .c' $J) <<'PY' | tee /tmp/pt.txt
import sys
from gmpy2 import iroot
v = list(map(int, sys.argv[1:])); ns, cs = v[0::2], v[1::2]
N = ns[0] * ns[1] * ns[2]
x = sum(c * (N // n) * pow(N // n, -1, n) for n, c in zip(ns, cs)) % N    # CRT by hand
m, exact = iroot(x, 3)
print(f"    CRT modulus {N.bit_length()} bits, exact cube root: {exact}", file=sys.stderr)
print(int(m).to_bytes((int(m).bit_length() + 7) // 8, "big").decode())
PY
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
