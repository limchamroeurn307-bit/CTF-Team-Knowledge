#!/usr/bin/env bash
# 06 Anti-debugging from a Kali terminal: see the check fail under ltrace, patch jne->jmp with dd,
# then read strcmp's second argument with ltrace on the patched copy.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/06
echo AAAA | ltrace ./crackme 2>&1 | grep -E 'ptrace|Debugger' | head -2
line=$(objdump -d -M intel ./crackme | grep -A2 'call.*<ptrace@plt>' | grep -E '\sjne\s')
echo "[*] check: $line"
off=$(( 0x$(awk -F: '{gsub(/ /,"",$1); print $1}' <<<"$line") ))
byte=$(xxd -s $off -l 1 -p ./crackme)
echo "[*] byte at file offset $off = $byte (75 = short jne); patch to eb (short jmp)"
cp ./crackme /tmp/r06.patched
printf '\xeb' | dd of=/tmp/r06.patched bs=1 seek=$off conv=notrunc status=none
echo AAAA | ltrace -s 64 -e strcmp /tmp/r06.patched 2>&1 | grep strcmp | tee /tmp/r06
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r06 | head -1)"
