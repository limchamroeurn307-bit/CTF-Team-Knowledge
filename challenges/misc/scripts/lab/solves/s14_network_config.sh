#!/usr/bin/env bash
# 14 Router config from a Kali terminal: grep the risky lines, then decode the Cisco type 7 password in pure bash
# (XOR with the published key string, starting at the offset given by the first two digits).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=14; C=../public/$N/running-config.txt
grep -E 'enable secret|username|snmp-server|transport input|ip address' $C
X='dsfd;kfoA,.iyewrkldJKDHSUBsgvca69834ncxv9873254k;fg87'
enc=$(grep -oP 'password 7 \K\S+' $C); seed=$(( 10#${enc:0:2} )); hex=${enc:2}
for ((i = 0; i < ${#hex} / 2; i++)); do
  k=$(printf '%d' "'${X:$(( (seed + i) % ${#X} )):1}")
  printf "\\x%02x" $(( 16#${hex:2*i:2} ^ k ))
done | xargs -0 printf '%b\n' | tee /tmp/m$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/m$N | head -1)"
