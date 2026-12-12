#!/usr/bin/env bash
# 17 ECB cut-and-paste from a Kali terminal: ncat as a coprocess, register two crafted emails,
# glue blocks together with bash substrings (32 hex chars = one 16-byte block) and log in.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
coproc NC { ncat 127.0.0.1 6017; }
exec {IN}<&"${NC[0]}" {OUT}>&"${NC[1]}"
ask() { printf '%s\n' "$1" >&$OUT; read -t 5 -r R <&$IN; echo "$R"; }
read -t 5 -r banner <&$IN; echo "    $banner"
# block 1 = 'email=' + 10 x A, block 2 = 'admin' + 11 bytes of 0x0b (a valid PKCS#7 tail)
T1=$(ask "register AAAAAAAAAAadmin$(printf '\x0b%.0s' {1..11})Z")
# 'email=' (6) + 13-char email + '&role=' ... puts the role value at the start of block 3
T2=$(ask "register bob@lab.test0")
echo "    token 2 blocks: $(fold -w32 <<< "$T2" | tr '\n' ' ')"
FORGED=${T2:0:64}${T1:32:32}
ask "login $FORGED" | tee /tmp/c17.txt
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/c17.txt | head -1)"
