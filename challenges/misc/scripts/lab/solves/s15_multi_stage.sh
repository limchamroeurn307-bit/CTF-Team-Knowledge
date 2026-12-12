#!/usr/bin/env bash
# 15 Multi-stage from a Kali terminal: file/binwalk show data after the PNG, unzip reads the appended zip,
# a bash Morse table decodes the text, base32 -d finishes.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=15; P=../public/$N/poster.png
file $P; echo "[*] bytes after IEND: $(( $(stat -c %s $P) - $(grep -boa IEND $P | cut -d: -f1) - 8 ))"
unzip -o -q $P -d /tmp/z$N 2>/dev/null || true; cat /tmp/z$N/radio_log.txt | cut -c1-70
declare -A M=([.-]=A [-...]=B [-.-.]=C [-..]=D [.]=E [..-.]=F [--.]=G [....]=H [..]=I [.---]=J [-.-]=K [.-..]=L [--]=M [-.]=N [---]=O [.--.]=P [--.-]=Q [.-.]=R [...]=S [-]=T [..-]=U [...-]=V [.--]=W [-..-]=X [-.--]=Y [--..]=Z [-----]=0 [.----]=1 [..---]=2 [...--]=3 [....-]=4 [.....]=5 [-....]=6 [--...]=7 [---..]=8 [----.]=9 [..--.-]=_ [-...-]==)
b32=""; for c in $(sed -n 2p /tmp/z$N/radio_log.txt); do b32+="${M[$c]}"; done
echo "[*] Morse -> $b32"
echo "$b32" | base32 -d | tee /tmp/m$N; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/m$N | head -1)"
