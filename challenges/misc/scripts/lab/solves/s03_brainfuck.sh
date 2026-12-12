#!/usr/bin/env bash
# 03 Brainfuck from a Kali terminal: identify by the character set, run with the `beef` interpreter (apt install beef).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/03/program.txt
echo "[*] characters used: $(tr -d '\n' < $P | fold -w1 | sort -u | tr -d '\n')"
beef $P | tee /tmp/m03; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/m03 | head -1)"
