#!/usr/bin/env bash
# 02 Vigenère on Kali: no stock CLI breaks it, so use the team script (period by IC, key by chi-squared).
# Online alternative: dcode.fr/vigenere-cipher or guballa.de/vigenere-solver.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/02
S=../../classic_solver.py                       # challenges/cryptography/scripts/classic_solver.py
python3 $S analyze $P/ciphertext.txt
python3 $S vigenere $P/ciphertext.txt | grep -E 'key length .*<-|^key' 
OUT=$(python3 $S vigenere $P/ciphertext.txt)
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' <<<"$OUT" | head -1)"
