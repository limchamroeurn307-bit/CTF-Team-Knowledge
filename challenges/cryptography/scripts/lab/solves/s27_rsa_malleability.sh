#!/usr/bin/env bash
# 27 Textbook RSA malleability from a Kali terminal: send c * 2^e mod n (bc does the big numbers),
# the oracle returns 2m, divide by 2 mod n.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
coproc NC { ncat 127.0.0.1 6027; }
exec {IN}<&"${NC[0]}" {OUT}>&"${NC[1]}"
ask() { printf '%s\n' "$1" >&$OUT; read -t 5 -r R <&$IN; echo "$R"; }
read -t 5 -r L <&$IN; n=${L#n = }; read -t 5 -r L <&$IN; e=${L#e = }; read -t 5 -r L <&$IN; c=${L#c = }; read -t 5 -r _ <&$IN
B() { BC_LINE_LENGTH=0 bc <<< "$1"; }
c_hex=$(B "obase=16; $c" | tr A-F a-f)
echo "    decrypt c      -> $(ask "decrypt $c_hex")"
c2=$(python3 -c "print(hex($c * pow(2, $e, $n) % $n)[2:])")
m2=$(ask "decrypt $c2")
echo "    decrypt c*2^e  -> ${m2:0:40}..."
python3 -c "n=$n; m=int('$m2',16)*pow(2,-1,n)%n; print(m.to_bytes((m.bit_length()+7)//8,'big').decode())" | tee /tmp/c27.txt
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/c27.txt | head -1)"
