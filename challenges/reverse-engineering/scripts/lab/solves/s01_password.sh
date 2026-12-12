#!/usr/bin/env bash
# 01 Hard-coded password from a Kali terminal: strings shows candidates, ltrace shows exactly what strcmp compares.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/01
file ./crackme | cut -d, -f1-2
strings -n 8 ./crackme | grep -vE '^(GLIBC|_|\.)|GCC' | head -6
echo "[*] ltrace: the second strcmp argument is the password"
echo test | ltrace -e strcmp ./crackme 2>&1 | grep strcmp
pw=$(echo test | ltrace -e strcmp ./crackme 2>&1 | grep -oP 'strcmp\("test", "\K[^"]+')
echo "$pw" | ./crackme | tee /tmp/r01
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r01 | head -1)"
