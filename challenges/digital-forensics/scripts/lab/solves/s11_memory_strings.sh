#!/usr/bin/env bash
# 11 Memory image from a Kali terminal: strings -a (ASCII) and strings -el (16-bit little-endian, i.e. UTF-16LE),
# with -t x offsets so you can jump to the context with xxd. (Real OS dumps: Volatility 3, see the guide.)
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=11; M=../public/$N/memdump.raw
strings -a -t x $M | grep -E 'nc -lvnp|HISTFILE|wget|CTF\{' 
echo "[*] ASCII FLAG hits: $(strings -a $M | grep -c 'FLAG{' || true)"
strings -a -t x -el $M | tee /tmp/f$N
off=$(grep FLAG /tmp/f$N | awk '{print $1}'); xxd -s 0x$off -l 48 $M
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f$N | head -1)"
