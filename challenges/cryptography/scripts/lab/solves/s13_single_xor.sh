#!/usr/bin/env bash
# 13 Single-byte XOR on Kali: try all 255 keys with perl, keep the output containing the flag format.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
xxd -r -p ../public/13/ciphertext.hex > /tmp/c13.bin
for k in $(seq 1 255); do
  pt=$(perl -0777 -pe "s/(.)/chr(ord(\$1)^$k)/ges" /tmp/c13.bin | tr -d '\0')
  if grep -q 'FLAG{' <<<"$pt"; then printf 'key 0x%02x: %s\n' "$k" "${pt:0:80}"; echo "$pt" > /tmp/c13.txt; fi
done
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' /tmp/c13.txt | head -1)"
