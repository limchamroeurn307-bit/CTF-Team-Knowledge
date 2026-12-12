#!/usr/bin/env bash
# 34 Pollard p-1 (p-1 is smooth): a = 2^(product of small prime powers) mod n, then gcd(a-1, n) = p.
# Equivalent Kali tool, not run in this lab: RsaCtfTool --attack pollard_p_1.
# Last step on every RSA lab: build a private key PEM from p, then openssl decrypts with no padding.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
J=../public/34/pub.json
N=$(jq -r .n $J); E=$(jq -r .e $J); C=$(jq -r .c $J)
echo "    n: $(python3 -c "print(($N).bit_length())") bits, e = $E"
PP=$(python3 - "$N" <<'PY'
import sys
from gmpy2 import isqrt, is_square, iroot
n = int(sys.argv[1])
from math import gcd
from sympy import primerange
a = 2
for q in primerange(2, 2**16):
    a = pow(a, q ** 2, n)                   # q^2 covers primes that appear twice in p-1
print(gcd(a - 1, n))
PY
)
echo "    p = ${PP:0:30}..."
python3 -c "from Crypto.PublicKey import RSA; n,e,p=$N,$E,$PP; q=n//p; print(RSA.construct((n,e,pow(e,-1,(p-1)*(q-1)),p,q)).export_key().decode())" > /tmp/key.pem
openssl rsa -in /tmp/key.pem -check -noout
python3 -c "n,c=$N,$C; print(c.to_bytes((n.bit_length()+7)//8,\"big\").hex())" | xxd -r -p > /tmp/ct.bin
openssl pkeyutl -decrypt -inkey /tmp/key.pem -pkeyopt rsa_padding_mode:none -in /tmp/ct.bin | tr -d '\0' | tee /tmp/pt.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
