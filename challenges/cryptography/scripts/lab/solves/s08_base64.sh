#!/usr/bin/env bash
# 08 Nested base64 on Kali: loop base64 -d (fixing URL-safe characters and padding) until the flag appears.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
d=$(tr -d '\n' < ../public/08/blob.txt)
i=0
while ! grep -q 'FLAG{' <<<"$d"; do
  d=$(tr -- '-_' '+/' <<<"$d")                           # URL-safe -> standard alphabet
  while (( ${#d} % 4 )); do d+="="; done                 # restore padding
  d=$(base64 -d <<<"$d"); i=$((i+1))
done
echo "[*] layers: $i"
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' <<<"$d" | head -1)"
