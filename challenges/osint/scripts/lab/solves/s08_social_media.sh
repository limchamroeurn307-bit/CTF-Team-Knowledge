#!/usr/bin/env bash
# 08 Social media export from a Kali terminal: jq prints every post with alt text, replies and edit history.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
J=../public/08/account_export.json
jq -r '"@\(.handle): \(.bio)"' $J
jq -r '.posts[] | "\(.created)  \(.text)", (.media[]? | "    alt: \(.alt_text)"), (.reply_to // empty | "    reply to @\(.)"), (.edits[]? | "    EDITED \(.edited): \(.previous_text)")' $J | tee /tmp/o08
place=$(grep -oP 'EDITED .*First shift at \K.*(?= today)' /tmp/o08)
echo "[*] workplace before the edit: $place"
echo "[+] FLAG: FLAG{$(echo "$place" | sed 's/é/e/g' | tr 'A-Z ' 'a-z_')}"
