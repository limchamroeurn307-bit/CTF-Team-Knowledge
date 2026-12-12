#!/usr/bin/env bash
# 04 Substitution on Kali: letter frequencies with coreutils, then a solver (no stock CLI solves 26! keys).
# Online alternative: quipqiup.com (paste the ciphertext).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/04
echo "[*] top letters (compare with English ETAOINSHRDLU):"
tr -cd 'a-zA-Z' < $P/ciphertext.txt | tr 'A-Z' 'a-z' | fold -w1 | sort | uniq -c | sort -rn | head -8 | tr '\n' ' '; echo
echo "[*] most common 3-letter words (likely THE/AND):"
tr -cs 'a-zA-Z' '\n' < $P/ciphertext.txt | tr 'A-Z' 'a-z' | awk 'length==3' | sort | uniq -c | sort -rn | head -3 | tr '\n' ' '; echo
echo "[*] quadgram hill climbing (lab solver)"
OUT=$(python3 s04_substitution.py | tail -3)
echo "$OUT"
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' <<<"$OUT" | head -1)"
