#!/usr/bin/env bash
# 04 Embedded files from a Kali terminal: find the JPEG end marker and the ZIP signature with grep -obUaP,
# carve with dd from the offset, extract with unzip. (`binwalk -e cat.jpg` / `foremost` automate this; binwalk is broken on this lab machine.)
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
W=$(mktemp -d); cp ../public/04/cat.jpg $W/; cd $W
ls -l cat.jpg | awk '{print "[*] size", $5}'
LC_ALL=C grep -obUaP '\xff\xd9' cat.jpg | head -1 | cut -d: -f1 | xargs echo "[*] first FF D9 (JPEG end) at"
zip_at=$(LC_ALL=C grep -obUaP 'PK\x03\x04' cat.jpg | head -1 | cut -d: -f1); echo "[*] ZIP local header at $zip_at"
dd if=cat.jpg of=tail.zip bs=1 skip=$zip_at status=none && unzip -o tail.zip
cat secret/flag.txt | tee /tmp/f04
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f04 | head -1)"
