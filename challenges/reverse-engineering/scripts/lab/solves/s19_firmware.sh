#!/usr/bin/env bash
# 19 Firmware from a Kali terminal: xxd shows the vendor header, grep -obUaP finds the gzip magic (binwalk -e does
# this automatically), dd + tar unpack the filesystem, grep finds the config, base64 + a key XOR decode it.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=19; cd ../public/$N
xxd -l 48 firmware.bin
off=$(LC_ALL=C grep -obUaP '\x1f\x8b\x08' firmware.bin | head -1 | cut -d: -f1); echo "[*] gzip at offset $off"
rm -rf /tmp/fw$N; mkdir -p /tmp/fw$N
dd if=firmware.bin bs=1 skip=$off status=none | tar -xz -C /tmp/fw$N; find /tmp/fw$N -type f | sed "s#/tmp/fw$N/##"
grep -r 'password' /tmp/fw$N/rootfs/etc/; key=$(grep -oP 'KEY = "\K[^"]+' /tmp/fw$N/rootfs/www/cgi-bin/login.lua); echo "[*] key $key"
enc=$(grep -oP 'password_enc=\K\S+' /tmp/fw$N/rootfs/etc/config/admin.cfg)
python3 -c "import base64,sys; k=sys.argv[2].encode(); r=base64.b64decode(sys.argv[1]); print(bytes(c ^ k[i % len(k)] for i, c in enumerate(r)).decode())" "$enc" "$key" | tee /tmp/r$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
