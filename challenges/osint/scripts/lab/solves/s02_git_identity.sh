#!/usr/bin/env bash
# 02 Commit metadata from a Kali terminal: every author identity with counts, then the odd one in context.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/02/tool-repo
git log --all --format='%an <%ae>' | sort | uniq -c | sort -rn
git log --all --format='%h %ad %an <%ae> %s' --date=iso --reverse -- README.md scan.py
name=$(git log --all --format='%an' | grep -v nightowl | head -1)
echo "[*] the only non-pseudonymous identity, editing the same files minutes before 'nightowl': $name"
echo "[+] FLAG: FLAG{$(tr 'A-Z ' 'a-z_' <<<"$name")}"
