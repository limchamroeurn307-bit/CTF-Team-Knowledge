#!/usr/bin/env bash
# 03 LSB steganography from a Kali terminal. On Kali the usual first command is:
#     zsteg -a holiday.png          (gem install zsteg)  -> lists b1,r,msb,xy ... text
# zsteg could not be installed in the lab machine (no rubygems access), so the verified run uses
# the team's stego_check.py, which tries the same LSB variants (R/G/B/A/RGB, MSB/LSB-first).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/03/holiday.png
file $P
exiftool -s -s -s -Comment $P || true
python3 ../../stego_check.py $P | sed -n '/\[LSB\]/,$p' | tee /tmp/f03
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f03 | head -1)"
