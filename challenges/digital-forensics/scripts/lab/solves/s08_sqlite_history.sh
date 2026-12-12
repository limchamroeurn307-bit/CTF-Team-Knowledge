#!/usr/bin/env bash
# 08 Chrome History from a Kali terminal: sqlite3 on a copy, convert Chrome time in SQL, base64 -d the odd parameter.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
W=$(mktemp -d); cp ../public/08/History $W/; cd $W
sqlite3 History '.tables'
sqlite3 -separator ' | ' History "SELECT datetime(last_visit_time/1000000 - 11644473600, 'unixepoch'), visit_count, url FROM urls ORDER BY last_visit_time;"
note=$(sqlite3 History "SELECT url FROM urls WHERE url LIKE '%note=%';" | sed 's/.*note=//')
pad=$(( (4 - ${#note} % 4) % 4 )); [ $pad -gt 0 ] && note+=$(printf '=%.0s' $(seq $pad))
echo "$note" | tr -- '-_' '+/' | base64 -d | tee /tmp/f08; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f08 | head -1)"
