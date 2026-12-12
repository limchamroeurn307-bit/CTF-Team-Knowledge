#!/usr/bin/env bash
# 09 Go binary from a Kali terminal: nm shows main.* (Go keeps symbols), nm -S gives the flag length,
# gdb stops in runtime.memequal (Go ABI: RAX, RBX = the two strings, RCX = length).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=09; cd ../public/$N
file -b crackme | cut -d, -f1-2
nm -S crackme | grep ' main\.'
n=$(( 0x$(nm -S crackme | awk '$4=="main.enc"{print $2}') )); echo "[*] main.enc is $n bytes"
printf 'A%.0s' $(seq $n) > /tmp/in$N; echo >> /tmp/in$N
gdb -q -batch -ex "break runtime.memequal if \$rcx == $n" -ex "run < /tmp/in$N" -ex 'x/s $rax' -ex 'x/s $rbx' ./crackme 2>&1 | grep '^0x' | tee /tmp/r$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
