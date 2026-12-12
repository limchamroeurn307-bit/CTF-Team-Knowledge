#!/usr/bin/env bash
# 32 Wiener's attack (huge e = small d): continued-fraction convergents k/d of e/n; the right one gives
# integer p, q. Equivalent Kali tool, not run in this lab: RsaCtfTool --attack wiener.
# Last step on every RSA lab: build a private key PEM from p, then openssl decrypts with no padding.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
J=../public/32/pub.json
N=$(jq -r .n $J); E=$(jq -r .e $J); C=$(jq -r .c $J)
echo "    n: $(python3 -c "print(($N).bit_length())") bits, e = $E"
PP=$(python3 - "$N" <<'PY'
import sys
from gmpy2 import isqrt, is_square, iroot
n = int(sys.argv[1])
import json
e = json.load(open("../public/32/pub.json"))["e"]
a, b, h0, h1, k0, k1 = e, n, 0, 1, 1, 0
while b:
    t = a // b; a, b = b, a - t * b
    h0, h1, k0, k1 = h1, t * h1 + h0, k1, t * k1 + k0       # convergent h1/k1 = k/d
    if h1 and (e * k1 - 1) % h1 == 0:
        s = n - (e * k1 - 1) // h1 + 1                       # p + q
        D = s * s - 4 * n
        if D >= 0 and is_square(D):
            print((s - isqrt(D)) // 2); break
PY
)
echo "    p = ${PP:0:30}..."
python3 -c "from Crypto.PublicKey import RSA; n,e,p=$N,$E,$PP; q=n//p; print(RSA.construct((n,e,pow(e,-1,(p-1)*(q-1)),p,q)).export_key().decode())" > /tmp/key.pem
openssl rsa -in /tmp/key.pem -check -noout
python3 -c "n,c=$N,$C; print(c.to_bytes((n.bit_length()+7)//8,\"big\").hex())" | xxd -r -p > /tmp/ct.bin
openssl pkeyutl -decrypt -inkey /tmp/key.pem -pkeyopt rsa_padding_mode:none -in /tmp/ct.bin | tr -d '\0' | tee /tmp/pt.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
