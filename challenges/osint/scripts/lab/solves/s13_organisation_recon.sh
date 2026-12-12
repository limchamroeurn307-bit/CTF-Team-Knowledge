#!/usr/bin/env bash
# 13 Organisation recon from a Kali terminal: grep names/roles and emails out of the site copy, derive the format.
# (Live: theHarvester, hunter.io, LinkedIn searches; not run here.)
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
S=../public/13/site
paste -d'|' <(grep -oP '<h3>\K[^<]+' $S/team.html) <(grep -oP 'class="role">\K[^<]+' $S/team.html)
grep -ohP '[\w.+-]+@lotus-trading\.example' $S/*.html | sort -u
cfo=$(paste -d'|' <(grep -oP '<h3>\K[^<]+' $S/team.html) <(grep -oP 'class="role">\K[^<]+' $S/team.html) | grep Financial | cut -d'|' -f1)
addr="$(echo "$cfo" | tr 'A-Z ' 'a-z.')@lotus-trading.example"; echo "[*] CFO $cfo -> $addr (format first.last)"
echo "[+] FLAG: FLAG{$addr}"
