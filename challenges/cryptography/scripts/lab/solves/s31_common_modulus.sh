#!/usr/bin/env bash
# 31 Common modulus: same n, coprime e1 and e2. Bezout s1*e1 + s2*e2 = 1, so c1^s1 * c2^s2 = m.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
J=../public/31/two_ciphertexts.json
python3 - $(jq -r '.n, .e1, .c1, .e2, .c2' $J) <<'PY' | tee /tmp/pt.txt
import sys
n, e1, c1, e2, c2 = map(int, sys.argv[1:])
def egcd(a, b):
    if b == 0:
        return a, 1, 0
    g, x, y = egcd(b, a % b)
    return g, y, x - (a // b) * y
g, s1, s2 = egcd(e1, e2)
print(f"    {s1}*{e1} + {s2}*{e2} = {g}", file=sys.stderr)
m = pow(c1, s1, n) * pow(c2, s2, n) % n           # negative exponent = modular inverse (Python 3.8+)
print(m.to_bytes((m.bit_length() + 7) // 8, "big").decode())
PY
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
