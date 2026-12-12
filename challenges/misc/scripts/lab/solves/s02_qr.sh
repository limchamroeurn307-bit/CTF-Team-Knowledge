#!/usr/bin/env bash
# 02 QR code from a Kali terminal: zbarimg fails on the inverted code; invert with ImageMagick and scan again.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/02/badge.png
zbarimg --raw -q $P || echo "[*] zbarimg: nothing decoded (white modules on black)"
convert $P -negate /tmp/m02.png
zbarimg --raw -q /tmp/m02.png | tee /tmp/m02
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/m02 | head -1)"
