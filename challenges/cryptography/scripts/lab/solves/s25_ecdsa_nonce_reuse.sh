#!/usr/bin/env bash
# 25 ECDSA nonce reuse: jq shows the repeated r, python3 does the two modular formulas, openssl decrypts.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
J=../public/25/signatures.json
echo "    r values: $(jq -r '.signatures[].r' $J | cut -c1-20 | sort | uniq -c | tr -s ' ' | tr '\n' ';')"
d=$(python3 - $J <<'PY'
import hashlib, json, sys
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141     # secp256k1 order
s1, s2 = json.load(open(sys.argv[1]))["signatures"]
z = lambda m: int.from_bytes(hashlib.sha256(m.encode()).digest(), "big")
k = (z(s1["msg"]) - z(s2["msg"])) * pow(s1["s"] - s2["s"], -1, N) % N     # same k in both
print((s1["s"] * k - z(s1["msg"])) * pow(s1["r"], -1, N) % N)             # private key
PY
)
echo "    d = $d"
dec() { printf %s "${2:32}" | xxd -r -p | openssl enc -d -aes-256-cbc -K "$1" -iv "${2:0:32}"; }   # key hex, IV||CT hex
dec "$(printf %s "$d" | sha256sum | cut -d' ' -f1)" "$(jq -r .flag_enc $J)" | tee /tmp/c25.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/c25.txt | head -1)"
