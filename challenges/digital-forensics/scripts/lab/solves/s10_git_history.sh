#!/usr/bin/env bash
# 10 Git history from a Kali terminal: log of all branches, then the patches that touched config.env.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
W=$(mktemp -d); cp -r ../public/10/repo $W/; cd $W/repo
cat config.env
git log --oneline --all
git log -p --all -- config.env | grep -E '^(commit|[-+]DB_PASS)' | tee /tmp/f10
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f10 | head -1)"
