#!/usr/bin/env bash
# 11 Mixed representations on Kali: printf for decimal and \u escapes, uconv (ICU) for fullwidth -> ASCII.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
IFS='|' read -r p1 p2 p3 p4 < ../public/11/message.txt
a=$(for n in $p1; do printf "\\x$(printf %x "$n")"; done)                   # decimal ASCII codes
b=$(printf '%b' "$(echo $p2)")                                               # \uXXXX escapes
c=$(echo $p3 | uconv -x Any-NFKC)                                            # fullwidth letters -> ASCII
d=$(printf "\\x$(printf %x $(echo $p4))")
echo "[*] parts: $a | $b | $c | $d"
echo "[+] FLAG: $a$b$c$d"
