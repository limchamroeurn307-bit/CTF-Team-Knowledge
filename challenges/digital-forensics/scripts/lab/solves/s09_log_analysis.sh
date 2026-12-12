#!/usr/bin/env bash
# 09 auth.log from a Kali terminal: count failures per IP, pivot on the top IP, read its sudo command, base64 -d.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
L=../public/09/auth.log
grep 'Failed password' $L | grep -oP 'from \K\S+' | sort | uniq -c | sort -rn | head -3
ip=$(grep 'Failed password' $L | grep -oP 'from \K\S+' | sort | uniq -c | sort -rn | awk 'NR==1{print $2}')
grep "Accepted" $L | grep "$ip"
user=$(grep "Accepted" $L | grep "$ip" | grep -oP 'for \K\S+' | head -1)
grep "sudo:.* $user :" $L
grep "sudo:.* $user :" $L | grep -oP 'echo \K\S+(?= \| base64 -d)' | base64 -d | tee /tmp/f09; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f09 | head -1)"
