#!/usr/bin/env bash
# 20 Small RSA modulus on Kali: jq pulls n, GNU factor splits the 88-bit n, python3 does d = e^-1 mod phi.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
J=../public/20/pubkey_and_ciphertexts.json
n=$(jq -r .n $J); e=$(jq -r .e $J)
read -r _ p q < <(factor "$n")
echo "    n = $n = $p x $q"
python3 - "$n" "$e" "$p" "$q" $(jq -r '.c[]' $J) <<'PY' | tee /tmp/c20.txt
import sys
n, e, p, q, *cs = map(int, sys.argv[1:])
d = pow(e, -1, (p - 1) * (q - 1))
print(b"".join(pow(c, d, n).to_bytes((n.bit_length() + 7) // 8, "big").lstrip(b"\0") for c in cs).decode())
PY
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/c20.txt | head -1)"
