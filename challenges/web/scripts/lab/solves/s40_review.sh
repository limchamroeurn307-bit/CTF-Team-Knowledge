#!/usr/bin/env bash
# 40 Source review from a Kali terminal: read the check, find the input that makes it true (empty token).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
T=http://localhost:5000
curl -s $T/review/source | grep -n -iE 'token|startswith|flag' | head -6
curl -s "$T/review/flag?token=" | tee /tmp/wk/w40; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w40 | head -1)"
