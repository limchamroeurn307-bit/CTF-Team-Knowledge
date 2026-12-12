#!/usr/bin/env bash
# 07 Encrypted ZIP from a Kali terminal: inspect with 7z/unzip, dictionary attack with fcrackzip, extract.
# (Same with john:  zip2john backup.zip > h.txt; john --wordlist=wordlist.txt h.txt; john --show h.txt)
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
W=$(mktemp -d); cp ../public/07/backup.zip ../public/07/wordlist.txt $W/; cd $W
unzip -Z -v backup.zip | grep -E 'file name|encrypted|compression method' | head -3 || true
pw=$(fcrackzip -u -D -p wordlist.txt backup.zip | grep -oP 'pw == \K\S+')
echo "[*] fcrackzip: password = $pw"
unzip -o -P "$pw" backup.zip >/dev/null && cat flag.txt | tee /tmp/f07
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f07 | head -1)"
