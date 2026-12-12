#!/usr/bin/env bash
# 10 Rust binary from a Kali terminal: nm -C demangles Rust (v0) names, objdump -C finds crackme::main's length
# check and its call to bcmp; gdb (PIE base 0x555555554000) prints both compared buffers.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=10; cd ../public/$N
nm -C crackme | grep ' crackme::'
body=$(objdump -d -M intel --no-show-raw-insn -C crackme | awk '/<crackme::main>:/,/^$/')
n=$(( $(grep -oP 'cmp\s+r[a-z]+,\K0x[0-9a-f]{1,4}\b' <<< "$body" | sort | uniq -c | sort -rn | head -1 | awk '{print $2}') ))
call=$(grep -oP '^\s*\K[0-9a-f]+(?=:\s+call.*<bcmp)' <<< "$body")
echo "[*] length $n, bcmp call at offset 0x$call"
printf 'A%.0s' $(seq $n) > /tmp/in$N; echo >> /tmp/in$N
gdb -q -batch -ex "break *(0x555555554000 + 0x$call)" -ex "run < /tmp/in$N" -ex 'x/s $rdi' -ex 'x/s $rsi' ./crackme 2>&1 | grep '^0x' | tee /tmp/r$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
