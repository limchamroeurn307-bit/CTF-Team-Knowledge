#!/usr/bin/env bash
# 42 AES-CBC bit flipping from a Kali terminal: the cookie is hex(IV || ciphertext); XOR IV bytes 5-9 with
# "guest" XOR "admin" (python3 one-liner for the byte math) and resend with curl.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
T=http://localhost:5000; J=/tmp/wk/w42.jar; rm -f $J
curl -s -c $J "$T/crypto/login?user=player" | jq -c .
c=$(awk '$6=="enc_session"{print $7}' $J); echo "[*] cookie: ${#c} hex chars = $(( ${#c} / 2 )) bytes (16 IV + blocks)"
curl -s -b $J $T/crypto/whoami | jq -c .
forged=$(python3 -c "
c = bytearray.fromhex('$c')
for i, (a, b) in enumerate(zip(b'guest', b'admin')): c[5 + i] ^= a ^ b
print(c.hex())")
curl -s -b "enc_session=$forged" $T/crypto/whoami | tee /tmp/wk/w42; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w42 | head -1)"
