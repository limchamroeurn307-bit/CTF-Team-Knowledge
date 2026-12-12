#!/usr/bin/env bash
# 02 XOR check from a Kali terminal: dump the `expected` and `key` arrays with gdb (no run needed), XOR them with perl.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/02
nm ./crackme | grep -E ' (expected|key)$'
exp=$(gdb -q -batch -ex 'x/40xb &expected' ./crackme | grep -o '0x[0-9a-f]\{2\}\b' | tr -d '\n' | sed 's/0x//g')
key=$(gdb -q -batch -ex 'x/4xb &key' ./crackme | grep -o '0x[0-9a-f]\{2\}\b' | tr -d '\n' | sed 's/0x//g')
echo "[*] key bytes: $key ($(echo $key | xxd -r -p))"
out=$(perl -e '@e = map hex, unpack "(A2)*", $ARGV[0]; @k = map hex, unpack "(A2)*", $ARGV[1];
               print join "", map chr($e[$_] ^ $k[$_ % 4]), 0..$#e' "$exp" "$key")
echo "[*] expected XOR key: $out"
flag=$(grep -ao 'FLAG{[^}]*}' <<<"$out" | head -1)
echo "$flag" | ./crackme
echo "[+] FLAG: $flag"
