#!/usr/bin/env bash
# 24 Truncated MAC from a Kali terminal: the tag is 1 byte, so try all 256 hex values for 'role=admin'.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
coproc NC { ncat 127.0.0.1 6024; }
exec {IN}<&"${NC[0]}" {OUT}>&"${NC[1]}"
ask() { printf '%s\n' "$1" >&$OUT; read -t 5 -r R <&$IN; echo "$R"; }
read -t 5 -r _ <&$IN
echo "    sign role=user  -> $(ask 'sign role=user')"
echo "    sign role=admin -> $(ask 'sign role=admin')"
for t in $(seq 0 255); do
  res=$(ask "verify role=admin $(printf %02x $t)")
  [[ $res == valid* ]] && { echo "    tag $(printf %02x $t): $res"; break; }
done
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' <<< "$res" | head -1)"
