#!/usr/bin/env bash
# 21 Diffie-Hellman invalid public key from a Kali terminal: send A = p-1, then the shared secret is 1 or p-1;
# try both keys SHA-256(str(s)) with openssl.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
coproc NC { ncat 127.0.0.1 6021; }
exec {IN}<&"${NC[0]}" {OUT}>&"${NC[1]}"
read -t 5 -r L1 <&$IN; for i in 1 2 3; do read -t 5 -r _ <&$IN; done
p=${L1#p = }
pm1=$(echo "$p - 1" | BC_LINE_LENGTH=0 bc)
echo "A $pm1" >&$OUT; read -t 5 -r CT <&$IN
for s in 1 "$pm1"; do
  key=$(printf %s "$s" | sha256sum | cut -d' ' -f1)
  if out=$(printf %s "${CT:32}" | xxd -r -p | openssl enc -d -aes-256-cbc -K "$key" -iv "${CT:0:32}" 2>/dev/null); then
    echo "    shared secret ${s:0:12}... -> $out"; break
  fi
done
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' <<< "$out" | head -1)"
