#!/usr/bin/env bash
# 07 Known plaintext on Kali: XOR the first 16 bytes with the PNG header to get the key, decrypt, check.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/07
hdr=89504e470d0a1a0a0000000d49484452                     # every PNG starts with these 16 bytes
ct=$(xxd -p -l 16 $P/secret.png.enc)
ks=$(python3 -c "print(bytes(a^b for a,b in zip(bytes.fromhex('$ct'), bytes.fromhex('$hdr'))).hex())")
echo "[*] key stream from the header: $ks   (repeats after 12 bytes)"
key=${ks:0:24}
xortool-xor -h "$key" -f $P/secret.png.enc > /tmp/c07.png   # xortool-xor: XOR a file with a hex key
file /tmp/c07.png
strings /tmp/c07.png | grep FLAG | tee /tmp/c07.txt
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' /tmp/c07.txt | head -1)"
