#!/usr/bin/env bash
# 30 e = 3, no padding, short message: m^3 < n, so c is just m^3 and an integer cube root gives m.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
J=../public/30/pub.json
python3 - "$(jq -r .c $J)" "$(jq -r .n $J)" <<'PY' | tee /tmp/pt.txt
import sys
from gmpy2 import iroot
c, n = map(int, sys.argv[1:])
print(f"    c: {c.bit_length()} bits, n: {n.bit_length()} bits", file=sys.stderr)
m, exact = iroot(c, 3)
print(f"    exact cube root: {exact}", file=sys.stderr)
print(int(m).to_bytes((int(m).bit_length() + 7) // 8, "big").decode())
PY
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
