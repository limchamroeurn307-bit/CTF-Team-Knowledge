#!/usr/bin/env bash
# 09 Gravatar email lookup from a Kali terminal: jq gets the hash, bash builds candidate addresses from the staff
# list, md5sum finds the match. (Live: holehe / epieos / haveibeenpwned for an address; not run here.)
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/09
h=$(jq -r '.users[] | select(.name == "nightfox") | .avatar' $P/forum_users.json | grep -oP 'avatar/\K[0-9a-f]{32}'); echo "[*] hash $h"
grep -oP '^[A-Z][a-z]+ [A-Z][a-z]+(?= -)' $P/staff.txt | while read -r f l; do
  f=${f,,}; l=${l,,}
  for c in "$f.$l" "${f:0:1}$l" "$f${l:0:1}" "$f" "$l.$f" "${f}_$l"; do echo "$c@lotus-trading.example"; done
done > /tmp/c09; echo "[*] $(wc -l < /tmp/c09) candidates"
while read -r e; do [ "$(printf %s "$e" | md5sum | cut -d' ' -f1)" = "$h" ] && echo "$e"; done < /tmp/c09 | tee /tmp/o09
echo "[+] FLAG: FLAG{$(cat /tmp/o09)}"
