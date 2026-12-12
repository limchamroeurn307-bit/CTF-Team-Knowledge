#!/usr/bin/env bash
# 09 Little-endian hex words on Kali: reverse the 4 bytes of each 32-bit word, then xxd -r -p.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cat ../public/09/dump.txt
echo "[*] naive decode: $(tr -d ' ' < ../public/09/dump.txt | sed 's/0x//g' | xxd -r -p | tr -d '\0')"
OUT=$(for w in $(cat ../public/09/dump.txt); do echo "${w#0x}" | sed 's/../& /g' | awk '{print $4 $3 $2 $1}'; done | xxd -r -p | tr -d '\0')
echo "[*] per-word byte swap: $OUT"
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' <<<"$OUT" | head -1)"
