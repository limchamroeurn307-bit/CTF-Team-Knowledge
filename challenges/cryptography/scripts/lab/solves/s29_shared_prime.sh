#!/usr/bin/env bash
# 29 Shared prime across many keys: gcd of the victim's n with every other n. (For thousands of keys use
# a batch-GCD tool; 20 keys is a plain loop.) Then the same openssl raw decryption as the other RSA labs.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
J=../public/29/keys.json
I=$(jq -r .encrypted_for_index $J); N=$(jq -r ".moduli[$I]" $J); E=$(jq -r .e $J); C=$(jq -r .c $J)
echo "    $(jq '.moduli | length' $J) moduli, ciphertext for index $I"
PP=$(jq -r '.moduli[]' $J | python3 -c "
import sys, math
n = $N
for j, m in enumerate(map(int, sys.stdin)):
    g = math.gcd(n, m)
    if 1 < g < n:
        print(g); print(f'    shares a prime with index {j}', file=sys.stderr); break")
python3 -c "from Crypto.PublicKey import RSA; n,e,p=$N,$E,$PP; q=n//p; print(RSA.construct((n,e,pow(e,-1,(p-1)*(q-1)),p,q)).export_key().decode())" > /tmp/key.pem
openssl rsa -in /tmp/key.pem -check -noout
python3 -c "n,c=$N,$C; print(c.to_bytes((n.bit_length()+7)//8,\"big\").hex())" | xxd -r -p > /tmp/ct.bin
openssl pkeyutl -decrypt -inkey /tmp/key.pem -pkeyopt rsa_padding_mode:none -in /tmp/ct.bin | tr -d '\0' | tee /tmp/pt.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
