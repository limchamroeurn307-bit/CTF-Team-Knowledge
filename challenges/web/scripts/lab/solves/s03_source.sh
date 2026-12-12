#!/usr/bin/env bash
# 03 Client-side source from a Kali terminal: curl the page, grep comments and hidden elements.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
curl -s http://localhost:5000/about > /tmp/wk/w03
grep -oE '<!--.*-->' /tmp/wk/w03
grep -oiE '<[^>]+(display:\s*none|type="hidden")[^>]*>[^<]*' /tmp/wk/w03
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w03 | head -1)"
