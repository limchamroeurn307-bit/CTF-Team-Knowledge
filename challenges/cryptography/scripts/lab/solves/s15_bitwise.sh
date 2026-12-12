#!/usr/bin/env bash
# 15 Bitwise chain on Kali: read encrypt.py, then run the inverse steps in reverse order (python3 one-liner).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/15
grep -E 'x = |x \^' $P/encrypt.py
OUT=$(python3 -c "
c = bytes.fromhex(open('$P/output.hex').read().strip())
ror = lambda x, n: ((x >> n) | (x << (8 - n))) & 0xFF
print(bytes(ror(((b & 0x0F) << 4) | (b >> 4), 3) ^ (i * 7 & 0xFF) for i, b in enumerate(c)).decode())")
echo "[*] decrypted: $OUT"
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' <<<"$OUT" | head -1)"
