#!/usr/bin/env bash
# 14 Custom VM from a Kali terminal: nm -S finds code[] (address, size), objdump -s dumps .rodata, xxd turns it
# into bytes, awk disassembles groups of LOAD/XOR/ADD/ROL/CMP and inverts them.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=14; cd ../public/$N
read -r addr size < <(nm -S crackme | awk '$4=="code"{print $1, $2}')
read -r sec_addr sec_off < <(readelf -SW crackme | awk '$2==".rodata"{print $4, $5}')
off=$(( 0x$addr - 0x$sec_addr + 0x$sec_off ))
echo "[*] code[] at 0x$addr, $(( 0x$size )) bytes (file offset $off)"
dd if=crackme bs=1 skip=$off count=$(( 0x$size )) status=none | xxd -p -c2 > /tmp/vm.txt
head -5 /tmp/vm.txt | awk '{split("LOAD XOR ADD ROL CMP", n); op = strtonum("0x" substr($1,1,2)); printf "    %s 0x%s\n", n[op], substr($1,3,2)}'
awk 'BEGIN{FS=""} { op = strtonum("0x" substr($0,1,2)); a = strtonum("0x" substr($0,3,2))
  if (op == 1) i = a; if (op == 2) k = a; if (op == 3) d = a; if (op == 4) r = a
  if (op == 5) { x = and(or(rshift(a, r), lshift(a, 8 - r)), 255); f[i] = sprintf("%c", xor(and(x - d + 256, 255), k)); if (i > m) m = i }
} END { for (j = 0; j <= m; j++) printf "%s", f[j]; print "" }' /tmp/vm.txt | tee /tmp/r$N
./crackme <<< "$(cat /tmp/r$N)"; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
