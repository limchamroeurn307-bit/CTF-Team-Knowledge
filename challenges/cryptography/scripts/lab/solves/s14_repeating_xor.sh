#!/usr/bin/env bash
# 14 Repeating-key XOR on Kali: xortool guesses the key length and key (assuming space is the most common byte),
# then you read the key, fix obvious damage by hand and decrypt with xortool-xor.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
base64 -d ../public/14/ciphertext.b64 > /tmp/c14.bin
cd /tmp && rm -rf xortool_out
xortool -c 20 c14.bin 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^ *8:|possible key|^[A-Za-z]'
echo "[*] xortool's key has two unprintable bytes (columns where space wasn't the top byte)."
echo "[*] Read it as a word: OBS?DI?N -> guess OBSIDIAN and verify by decrypting:"
xortool-xor -s OBSIDIAN -f c14.bin > c14.txt
head -c 160 c14.txt; echo " ..."
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' c14.txt | head -1)"
