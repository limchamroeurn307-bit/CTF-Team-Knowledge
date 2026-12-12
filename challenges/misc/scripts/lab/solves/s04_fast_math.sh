#!/usr/bin/env bash
# 04 Timed questions from a Kali terminal: ncat as a bash coprocess, read each question, answer with $(( )).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
coproc NC { ncat 127.0.0.1 61004; }
exec {IN}<&"${NC[0]}" {OUT}>&"${NC[1]}"
read -t 5 -r banner <&$IN; echo "$banner"
while read -t 5 -r line <&$IN; do
  if [[ $line =~ ^Q([0-9]+):\ ([0-9]+)\ ([-+*])\ ([0-9]+) ]]; then
    ans=$(( ${BASH_REMATCH[2]} ${BASH_REMATCH[3]} ${BASH_REMATCH[4]} ))
    echo "$ans" >&$OUT
    [ "${BASH_REMATCH[1]}" = 30 ] && echo "    last: $line -> $ans"
  else
    echo "$line" | tee /tmp/m04; break
  fi
done
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/m04 | head -1)"
