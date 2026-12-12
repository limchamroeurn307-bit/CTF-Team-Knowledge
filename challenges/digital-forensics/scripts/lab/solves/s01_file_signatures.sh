#!/usr/bin/env bash
# 01 Broken file signatures from a Kali terminal: file + xxd to see the damage, printf | dd to restore the magic bytes.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
W=$(mktemp -d); cp ../public/01/evidence.dat $W/; cd $W
file evidence.dat
xxd evidence.dat | head -2
echo "[*] 'notes/flag.txt' + version/method fields = a ZIP whose PK\\x03\\x04 header was zeroed"
grep -c $'PK\x01\x02' evidence.dat >/dev/null && echo "[*] central directory signature PK 01 02 still present"
eocd=$(( $(stat -c %s evidence.dat) - 22 ))                  # end-of-central-directory = last 22 bytes (no comment)
xxd -s $eocd -l 4 evidence.dat
printf 'PK\x03\x04' | dd of=evidence.dat bs=1 seek=0 conv=notrunc status=none
printf 'PK\x05\x06' | dd of=evidence.dat bs=1 seek=$eocd conv=notrunc status=none
file evidence.dat
unzip -o evidence.dat
cat notes/flag.txt | tee /tmp/f01
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f01 | head -1)"
