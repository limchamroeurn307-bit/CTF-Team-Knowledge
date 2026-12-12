#!/usr/bin/env bash
# 20 Save editing from a Kali terminal: xxd shows the layout, printf | dd writes gold = 1000000 (0x000f4240,
# little-endian at offset 8), crc32 (or gzip's trailer) recomputes the checksum over bytes 0-27.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=20; rm -rf /tmp/g$N; cp -r ../public/$N /tmp/g$N; cd /tmp/g$N
objdump -d -M intel game | grep -o '0xedb88320' | head -1
xxd save.dat; ./game
printf '\x40\x42\x0f\x00' | dd of=save.dat bs=1 seek=8 conv=notrunc status=none
head -c 28 save.dat > body.bin; crc=$(crc32 body.bin); echo "[*] new crc32 $crc"
printf "\\x${crc:6:2}\\x${crc:4:2}\\x${crc:2:2}\\x${crc:0:2}" | xargs -0 printf '%b' | dd of=save.dat bs=1 seek=28 conv=notrunc status=none
xxd save.dat; ./game | tee /tmp/r$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
