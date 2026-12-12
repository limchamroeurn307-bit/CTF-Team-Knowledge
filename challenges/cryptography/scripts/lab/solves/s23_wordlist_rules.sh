#!/usr/bin/env bash
# 23 Password policy -> hashcat hybrid attack: -a 6 = wordlist + mask. Rule -j c capitalises each word,
# mask ?d?d?d?d?1 appends a 4-digit year and one symbol from the custom charset -1
# (inside a charset, ?? is a literal ?). Mode 1400 = SHA-256.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
P=../public/23
rm -f /tmp/c23.pot
hashcat -m 1400 -a 6 $P/hash.txt $P/wordlist.txt -j c -1 '!@#$%^&*??.' '?d?d?d?d?1' \
  --potfile-path /tmp/c23.pot --quiet --force >/dev/null 2>&1 || true
pw=$(cut -d: -f2- /tmp/c23.pot)
echo "    hashcat: $(cat /tmp/c23.pot)"
F=$(cat $P/flag.enc); key=$(printf %s "key:$pw" | sha256sum | cut -d' ' -f1)
printf %s "${F:32}" | xxd -r -p | openssl enc -d -aes-256-cbc -K "$key" -iv "${F:0:32}" | tee /tmp/c23.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/c23.txt | head -1)"
