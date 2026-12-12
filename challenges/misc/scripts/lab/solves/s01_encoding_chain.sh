#!/usr/bin/env bash
# 01 Encoding chain from a Kali terminal: base32 -d -> rev -> xxd -r -p -> base85 -> zlib -> tr (ROT13).
# coreutils has no RFC1924 base85 / raw zlib decoder, so those two steps are python3 one-liners
# (CyberChef recipe equivalent: From Base32, Reverse, From Hex, From Base85, Zlib Inflate, ROT13).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
M=../public/01/message.txt
base32 -d $M | head -c 40; echo " ..."
base32 -d $M | rev | xxd -r -p > /tmp/m01.b85
head -c 40 /tmp/m01.b85; echo " ..."
python3 -c "import base64,sys,zlib; sys.stdout.write(zlib.decompress(base64.b85decode(open('/tmp/m01.b85','rb').read())).decode())" > /tmp/m01.rot
cat /tmp/m01.rot; echo
tr 'A-Za-z' 'N-ZA-Mn-za-m' < /tmp/m01.rot | tee /tmp/m01; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/m01 | head -1)"
