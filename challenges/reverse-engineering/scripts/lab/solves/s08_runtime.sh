#!/usr/bin/env bash
# 08 Runtime value from a Kali terminal: find the required length, then let ltrace print memcmp's arguments.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/08
file ./crackme | grep -o 'stripped' || true
n=$(( $(objdump -d -M intel ./crackme | grep -A1 'call.*<strlen@plt>' | grep -oP 'cmp\s+rax,\K0x[0-9a-f]+') ))
echo "[*] input length checked against $n"
python3 -c "print('A' * $n)" | ltrace -e memcmp ./crackme 2>&1 | grep memcmp     # ltrace shows only pointers for memcmp
off=$(objdump -d ./crackme | grep -oP '^\s*\K[0-9a-f]+(?=:.*call.*<memcmp@plt>)')
echo "[*] call memcmp@plt at offset 0x$off; gdb loads PIE binaries at 0x555555554000"
python3 -c "print('A' * $n)" > /tmp/r08.in
gdb -q -batch -ex "break *(0x555555554000 + 0x$off)" -ex 'run < /tmp/r08.in' -ex 'x/s $rsi' ./crackme 2>&1 | grep -a 'FLAG' | tee /tmp/r08
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r08 | head -1)"
