#!/usr/bin/env bash
# 18 2DES meet-in-the-middle: the 2 x 65,536 table search needs a script (python3 heredoc),
# then openssl (legacy provider, DES is old) decrypts twice with the recovered keys.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
P=../public/18
read -r K1 K2 < <(python3 - "$P/known_pair.json" <<'PY'
import hashlib, json, sys
from Crypto.Cipher import DES
kp = json.load(open(sys.argv[1]))
P, C = bytes.fromhex(kp["plaintext"]), bytes.fromhex(kp["ciphertext"])
key = lambda s: hashlib.sha256(s.to_bytes(2, "big")).digest()[:8]
mid = {DES.new(key(s), DES.MODE_ECB).encrypt(P): s for s in range(65536)}       # forward half
s2 = next(s for s in range(65536) if DES.new(key(s), DES.MODE_ECB).decrypt(C) in mid)
s1 = mid[DES.new(key(s2), DES.MODE_ECB).decrypt(C)]
print(key(s1).hex(), key(s2).hex())
PY
)
echo "    k1 = $K1   k2 = $K2"
L="-provider legacy -provider default"
xxd -r -p $P/flag.enc | openssl enc -d -des-ecb -K "$K2" -nopad $L | openssl enc -d -des-ecb -K "$K1" $L | tee /tmp/c18.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/c18.txt | head -1)"
