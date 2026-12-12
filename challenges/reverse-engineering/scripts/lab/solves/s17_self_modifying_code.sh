#!/usr/bin/env bash
# 17 Self-modifying code from a Kali terminal: objdump of check() is garbage; gdb stops at main's call to check
# (after decryption) and dumps the section; objdump -b binary disassembles the dump; the stored bytes are the flag.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=17; cd ../public/$N
objdump -d -M intel --no-show-raw-insn -j secret crackme | sed -n '7,9p'
call=$(objdump -d --no-show-raw-insn crackme | grep -oP '^\s*\K[0-9a-f]+(?=:\s+call\s+\w+ <check>)')
s=$(nm crackme | awk '$3=="__start_secret"{print $1}'); e=$(nm crackme | awk '$3=="__stop_secret"{print $1}')
echo x | gdb -q -batch -ex "break *0x$call" -ex run -ex "dump binary memory /tmp/check.bin 0x$s 0x$e" ./crackme > /dev/null 2>&1
objdump -D -b binary -m i386:x86-64 -M intel --adjust-vma=0x$s /tmp/check.bin | grep 'BYTE PTR \[rbp' | head -3
objdump -D -b binary -m i386:x86-64 -M intel /tmp/check.bin | grep -oP 'mov\s+BYTE PTR \[rbp-0x[0-9a-f]+\],\K0x[0-9a-f]+' \
  | while read -r b; do printf "\\x${b#0x}"; done | xargs -0 printf '%b\n' | tee /tmp/r$N
echo "$(cat /tmp/r$N)" | ./crackme; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
