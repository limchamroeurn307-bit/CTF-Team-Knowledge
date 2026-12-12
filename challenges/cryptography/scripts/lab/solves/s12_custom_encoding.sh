#!/usr/bin/env bash
# 12 Custom base64 alphabet on Kali: copy the alphabets from encoder.py, translate back with tr, decode.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/12
ALPHA=$(grep -oP '^ALPHABET = "\K[^"]+' $P/encoder.py)
STD=$(grep -oP '^STD = "\K[^"]+' $P/encoder.py)
OUT=$(tr -- "$ALPHA" "$STD" < $P/encoded.txt | base64 -d)
echo "[*] decoded: $OUT"
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' <<<"$OUT" | head -1)"
