#!/usr/bin/env bash
# 13 Registry export from a Kali terminal: iconv (UTF-16 -> UTF-8), grep the keys, tr does ROT13 on UserAssist
# names. (Binary hives: regripper / regipy / reglookup, see the guide.)
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=13; iconv -f utf-16 -t utf-8 ../public/$N/NTUSER_export.reg > /tmp/r$N.txt
grep -A3 '\\Run\]' /tmp/r$N.txt
grep -A1 'RecentDocs' /tmp/r$N.txt | grep -oP 'hex:\K.*' | tr -d ',' | xxd -r -p | iconv -f utf-16le -t utf-8; echo
echo "[*] UserAssist value names, ROT13-decoded:"
sed -n '/UserAssist/,$p' /tmp/r$N.txt | grep -oP '^"\K[^"]+' | tr 'A-Za-z' 'N-ZA-Mn-za-m' | tee /tmp/f$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f$N | head -1)"
