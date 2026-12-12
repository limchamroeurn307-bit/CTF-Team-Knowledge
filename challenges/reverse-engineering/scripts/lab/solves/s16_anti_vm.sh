#!/usr/bin/env bash
# 16 Anti-VM from a Kali terminal: strings shows the checks, nm + readelf turn is_vm's address into a file
# offset, printf | dd patches 'xor eax,eax; ret' into a copy.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=16; cd ../public/$N
strings sample | grep -E 'proc|sys/|hypervisor|QEMU|VirtualBox|docker'
./sample || true
va=$(nm sample | awk '$3=="is_vm"{print $1}')
read -r sec_addr sec_off < <(readelf -SW sample | awk '$2==".text"{print $4, $5}')
off=$(( 0x$va - 0x$sec_addr + 0x$sec_off )); echo "[*] is_vm at 0x$va -> file offset $off"
cp sample /tmp/sample.patched
printf '\x31\xc0\xc3' | dd of=/tmp/sample.patched bs=1 seek=$off conv=notrunc status=none
objdump -d -M intel --start-address=0x$va --stop-address=$(( 0x$va + 3 )) /tmp/sample.patched | tail -2
/tmp/sample.patched | tee /tmp/r$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
