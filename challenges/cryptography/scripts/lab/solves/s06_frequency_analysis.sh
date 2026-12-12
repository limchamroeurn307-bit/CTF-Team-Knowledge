#!/usr/bin/env bash
# 06 Frequency analysis on Kali: index of coincidence with awk, then break the Caesar one with tr.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/06
for f in $P/mystery_*.txt; do
  tr -cd 'a-zA-Z' < "$f" | tr 'A-Z' 'a-z' | fold -w1 | sort | uniq -c | \
    awk -v f="$(basename "$f")" '{n+=$1; s+=$1*($1-1); top=top (NR<=4?$2:"")} END{printf "%s IC=%.4f top=%s\n", f, s/(n*(n-1)), top}' \
    < <(tr -cd 'a-zA-Z' < "$f" | tr 'A-Z' 'a-z' | fold -w1 | sort | uniq -c | sort -rn)
done
echo "[*] B: English IC (~0.066) but shifted top letters -> Caesar. A: flat (Vigenère). C: English top letters (transposition)."
a=abcdefghijklmnopqrstuvwxyz
for k in $(seq 1 25); do to="${a:k}${a:0:k}"; tr "$a${a^^}" "$to${to^^}" < $P/mystery_B.txt; done | grep -o 'FLAG{[a-z_]*' | head -1 | tee /tmp/c06.txt
first=$(cat /tmp/c06.txt); rest=$(grep -o 'rest of the flag is: .*' $P/README.txt | cut -d' ' -f6)
echo "[+] FLAG: ${first}${rest}"
