#!/usr/bin/env bash
# 07 Packed binary from a Kali terminal: spot UPX, unpack a copy with upx -d, then strings + ltrace as usual.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/07
strings ./crackme | grep -m2 UPX
echo "[*] entropy is high and strings are junk until unpacked: $(strings -n 12 ./crackme | wc -l) strings of 12+ chars"
cp ./crackme /tmp/r07 && upx -q -d /tmp/r07 | tail -2
file /tmp/r07 | cut -d, -f1-2
echo "[*] static binary (no ltrace): take lowercase word-like strings from the unpacked file and try each"
for pw in $(strings -n 12 /tmp/r07 | grep -E '^[a-z]+(_[a-z]+)+$' | head -20); do
  if echo "$pw" | /tmp/r07 | grep -q FLAG; then echo "[*] password: $pw"; break; fi
done
echo "$pw" | /tmp/r07 | tee /tmp/r07.out
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r07.out | head -1)"
