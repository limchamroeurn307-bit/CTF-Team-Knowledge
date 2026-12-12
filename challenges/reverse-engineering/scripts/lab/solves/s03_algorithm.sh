#!/usr/bin/env bash
# 03 Algorithm reversing from a Kali terminal: read the length and target bytes with objdump/gdb,
# then apply the inverse steps (python3 one-liner: Kali has no stock "inverse" tool).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/03
objdump -d -M intel ./crackme | awk '/<transform>:/,/^$/' | grep -E 'add|xor|shl|shr|or ' | head -8
n=$(( $(objdump -d -M intel ./crackme | awk '/<main>:/,/^$/' | grep -oP 'cmp\s+DWORD PTR \[rbp-0x[0-9a-f]+\],\K0x[0-9a-f]+' | head -1) ))
tgt=$(gdb -q -batch -ex "x/${n}xb &target" ./crackme | grep -o '0x[0-9a-f]\{2\}\b' | tr -d '\n' | sed 's/0x//g')
echo "[*] length $n, target $tgt"
flag=$(python3 -c "
t = bytes.fromhex('$tgt')[::-1]                                  # undo the reversal first
print(''.join(chr(((((x >> 1) | (x << 7)) & 0xFF) ^ 0x5A) - 3 * i & 0xFF) for i, x in enumerate(t)))")
echo "$flag" | ./crackme
echo "[+] FLAG: $flag"
