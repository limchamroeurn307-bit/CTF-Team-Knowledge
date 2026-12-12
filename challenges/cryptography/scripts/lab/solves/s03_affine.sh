#!/usr/bin/env bash
# 03 Affine on Kali: build the substitution alphabet for each of the 312 keys and decrypt with tr.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/03
a=abcdefghijklmnopqrstuvwxyz
for A in 1 3 5 7 9 11 15 17 19 21 23 25; do
  for B in $(seq 0 25); do
    enc=""
    for x in $(seq 0 25); do enc+=${a:$(( (A*x+B) % 26 )):1}; done    # plaintext letter x -> cipher letter
    pt=$(tr "$enc${enc^^}" "$a${a^^}" < $P/ciphertext.txt)
    if grep -q 'FLAG{' <<<"$pt"; then echo "a=$A b=$B -> $pt"; fi
  done
done | tee /tmp/c03.txt | cut -c1-120
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' /tmp/c03.txt | head -1)"
