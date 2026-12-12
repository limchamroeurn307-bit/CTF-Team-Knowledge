#!/usr/bin/env bash
# 35 Discrete log in a smooth-order group: factor p-1, then sympy's discrete_log (Pohlig-Hellman inside).
# In Sage: discrete_log(Mod(h, p), Mod(g, p)). Then openssl decrypts with key = SHA-256(str(x)).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
J=../public/35/dlp.json
x=$(python3 - $(jq -r '.p, .g, .h' $J) <<'PY'
import sys
from sympy import factorint
from sympy.ntheory import discrete_log
p, g, h = map(int, sys.argv[1:])
f = factorint(p - 1)
print(f"    p-1 = {' * '.join(f'{q}^{e}' if e > 1 else str(q) for q, e in sorted(f.items()))}", file=sys.stderr)
print(discrete_log(p, h, g))
PY
)
echo "    x = $x"
F=$(jq -r .flag_enc $J); key=$(printf %s "$x" | sha256sum | cut -d' ' -f1)
printf %s "${F:32}" | xxd -r -p | openssl enc -d -aes-256-cbc -K "$key" -iv "${F:0:32}" | tee /tmp/pt.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
