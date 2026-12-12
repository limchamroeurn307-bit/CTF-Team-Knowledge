#!/usr/bin/env bash
# 19 Keystream reuse on Kali: flag.enc XOR report.enc XOR report = flag. xortool-xor XORs several files at once
# (it repeats the shorter inputs, so cut everything to the flag's length first).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
cd ../public/19
n=$(stat -c %s flag.txt.enc)
head -c $n report.json > /tmp/r19; head -c $n report.json.enc > /tmp/re19
xortool-xor -f flag.txt.enc -f /tmp/re19 -f /tmp/r19 -n | tee /tmp/c19.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/c19.txt | head -1)"
