#!/usr/bin/env bash
# 18 Custom protocol from a Kali terminal: build the type-3 packet with printf (XOR 0x5A per byte, 8-bit sum),
# send it with ncat, decode the reply with xxd + bash arithmetic.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=18; cd ../public/$N
./client
objdump -d -M intel --no-show-raw-insn client | awk '/<send_pkt>:/,/^$/' | grep -E '0xc7|0x5a' | head -3
msg=getflag; pkt='\xc7\x03\x00'"$(printf '\\x%02x' ${#msg})"; sum=0
for ((i = 0; i < ${#msg}; i++)); do c=$(printf '%d' "'${msg:i:1}"); pkt+="$(printf '\\x%02x' $(( c ^ 0x5a )))"; sum=$(( (sum + c) & 255 )); done
pkt+="$(printf '\\x%02x' $sum)"; echo "[*] packet: $pkt"
printf "$pkt" | ncat -w 2 127.0.0.1 62018 | xxd -p | tr -d '\n' > /tmp/reply.hex
hex=$(cat /tmp/reply.hex); len=$(( 0x${hex:4:4} ))
for ((i = 0; i < len; i++)); do printf "\\x%02x" $(( 0x${hex:8+2*i:2} ^ 0x5a )); done | xargs -0 printf '%b\n' | tee /tmp/r$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
