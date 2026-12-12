#!/usr/bin/env bash
# 19 Access log from a Kali terminal: awk counts IPs and error codes, grep follows one IP, python3's unquote
# URL-decodes the web-shell commands (or paste them into CyberChef).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=19; L=../public/$N/access.log
awk '{print $1}' $L | sort | uniq -c | sort -rn | head -3
ip=$(awk '$9 ~ /^[45]/ {print $1}' $L | sort | uniq -c | sort -rn | awk 'NR==1{print $2}'); echo "[*] most errors: $ip"
grep "^$ip " $L | awk -F'"' '{print $2 "  |  " $6}' | cut -c1-120
grep "^$ip " $L | grep -oP '\?c=\K[^ ]+' | python3 -c "import sys, urllib.parse; [print(urllib.parse.unquote(l.strip())) for l in sys.stdin]" | tee /tmp/c$N
grep -oP 'echo \K\S+(?= \| base64 -d)' /tmp/c$N | base64 -d | tee /tmp/f$N; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f$N | head -1)"
