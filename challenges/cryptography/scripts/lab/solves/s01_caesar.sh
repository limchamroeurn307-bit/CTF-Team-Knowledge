#!/usr/bin/env bash
# 01 Caesar on Kali: brute-force all 25 shifts with tr, keep the line that contains the flag format.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/01
a=abcdefghijklmnopqrstuvwxyz
echo "[*] ciphertext: $(cat $P/ciphertext.txt)"
for k in $(seq 1 25); do
  to="${a:k}${a:0:k}"                                  # shift every letter by k
  echo "shift $k: $(tr "$a${a^^}" "$to${to^^}" < $P/ciphertext.txt)"
done | tee /tmp/c01.txt | grep 'FLAG{'
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' /tmp/c01.txt | head -1)"
