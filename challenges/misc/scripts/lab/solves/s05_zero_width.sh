#!/usr/bin/env bash
# 05 Zero-width characters from a Kali terminal: show them with grep -P / xxd, map U+200B/U+200C to bits with perl.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=../public/05/note.txt
echo "[*] bytes: $(wc -c < $N), visible characters: $(perl -CSD -pe 's/[\x{200b}\x{200c}]//g' $N | wc -m)"
grep -obP '\x{200b}|\x{200c}' $N | head -2
xxd $N | sed -n 2p
perl -CSD -ne 'print map { $_ eq "\x{200b}" ? 0 : 1 } /([\x{200b}\x{200c}])/g' $N > /tmp/m05.bits
echo "[*] $(wc -c < /tmp/m05.bits) bits"
perl -ne 'print pack("B*", $_)' /tmp/m05.bits | tee /tmp/m05; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/m05 | head -1)"
