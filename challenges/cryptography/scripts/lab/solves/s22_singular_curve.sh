#!/usr/bin/env bash
# 22 Singular curve: the algebra (recover a, b; map the cusp to addition) is a few python3 lines;
# openssl then decrypts with key = SHA-256(str(d)).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
J=../public/22/challenge.json
d=$(python3 - $J <<'PY'
import json, sys
c = json.load(open(sys.argv[1])); p, (xP, yP), (xQ, yQ) = c["p"], c["P"], c["Q"]
a = ((yP**2 - xP**3) - (yQ**2 - xQ**3)) * pow(xP - xQ, -1, p) % p
b = (yP**2 - xP**3 - a * xP) % p
assert a == b == 0, (a, b)                       # y^2 = x^3: a cusp
phi = lambda x, y: x * pow(y, -1, p) % p          # cusp group -> (GF(p), +)
print(phi(xQ, yQ) * pow(phi(xP, yP), -1, p) % p)
PY
)
echo "    a = b = 0 (cusp), d = $d"
F=$(jq -r .flag_enc $J); key=$(printf %s "$d" | sha256sum | cut -d' ' -f1)
printf %s "${F:32}" | xxd -r -p | openssl enc -d -aes-256-cbc -K "$key" -iv "${F:0:32}" | tee /tmp/c22.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/c22.txt | head -1)"
