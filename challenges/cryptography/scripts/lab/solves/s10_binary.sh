#!/usr/bin/env bash
# 10 7-bit binary on Kali: check the length, split into 7-bit groups with fold, convert each with printf.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
b=$(tr -cd '01' < ../public/10/bits.txt)
echo "[*] ${#b} bits; mod 8 = $(( ${#b} % 8 )), mod 7 = $(( ${#b} % 7 ))"
OUT=$(fold -w7 <<<"$b" | while read -r g; do printf "\\x$(printf %02x $((2#$g)))"; done)
echo "[*] decoded: $OUT"
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' <<<"$OUT" | head -1)"
