#!/usr/bin/env bash
# 26 Django PBKDF2 with hashcat (-m 10000). Hashcat wants the digest in base64, the leak has hex: convert it.
# Candidates = every word + every year 1950-2026 (awk builds the list).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
P=../public/26
IFS='$' read -r algo it salt hex < $P/hash.txt
echo "    $algo, $it iterations, salt $salt"
echo "$algo\$$it\$$salt\$$(xxd -r -p <<< "$hex" | base64 -w0)" > /tmp/h26.txt
awk '{for (y = 1950; y <= 2026; y++) print $0 y}' $P/wordlist.txt > /tmp/w26.txt
echo "    $(wc -l < /tmp/w26.txt) candidates"
rm -f /tmp/c26.pot
hashcat -m 10000 -a 0 /tmp/h26.txt /tmp/w26.txt --potfile-path /tmp/c26.pot --quiet --force >/dev/null 2>&1 || true
pw=$(awk -F: '{print $NF}' /tmp/c26.pot)
echo "    password: $pw"
dec() { printf %s "${2:32}" | xxd -r -p | openssl enc -d -aes-256-cbc -K "$1" -iv "${2:0:32}"; }   # key hex, IV||CT hex
dec "$(printf %s "$pw" | sha256sum | cut -d' ' -f1)" "$(cat $P/flag.enc)" | tee /tmp/c26.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/c26.txt | head -1)"
