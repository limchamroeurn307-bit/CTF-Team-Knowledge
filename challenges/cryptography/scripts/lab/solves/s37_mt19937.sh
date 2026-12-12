#!/usr/bin/env bash
# 37 Mersenne Twister state recovery: untemper the 624 draws, clone the generator, predict getrandbits(128).
# (The randcrack package does the same; not used in this lab.) openssl decrypts the AES-ECB prize file.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
P=../public/37
echo "    $(wc -w < $P/lottery_draws.txt) draws"
KEY=$(python3 - $P/lottery_draws.txt <<'PY'
import random, sys
def untemper(y):
    y ^= y >> 18
    y ^= (y << 15) & 0xEFC60000
    t = y
    for _ in range(5): t = y ^ ((t << 7) & 0x9D2C5680)
    y = t = t & 0xFFFFFFFF
    for _ in range(3): t = y ^ (t >> 11)
    return t
draws = list(map(int, open(sys.argv[1]).read().split()))
clone = random.Random(); clone.setstate((3, tuple(map(untemper, draws)) + (624,), None))
print(clone.getrandbits(128).to_bytes(16, "big").hex())
PY
)
echo "    predicted key $KEY"
xxd -r -p $P/prize.enc | openssl enc -d -aes-128-ecb -K "$KEY" -nopad | tr -d '\0' | tee /tmp/pt.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
