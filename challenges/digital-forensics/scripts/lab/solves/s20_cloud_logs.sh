#!/usr/bin/env bash
# 20 CloudTrail from a Kali terminal with jq: group by source IP + user agent, then list what the outside IP
# did, with request parameters.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=20; J=../public/$N/cloudtrail.json
jq -r '.Records[] | "\(.sourceIPAddress) \(.userAgent | split(" ")[0])"' $J | sort | uniq -c | sort -rn
ip=$(jq -r '.Records[].sourceIPAddress' $J | grep -v '^10\.' | sort -u | head -1); echo "[*] outside IP: $ip"
jq -r --arg ip "$ip" '.Records[] | select(.sourceIPAddress == $ip) | "\(.eventTime) \(.eventName) \(.errorCode // "ok") \(.requestParameters | tostring)"' $J | tee /tmp/f$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f$N | head -1)"
