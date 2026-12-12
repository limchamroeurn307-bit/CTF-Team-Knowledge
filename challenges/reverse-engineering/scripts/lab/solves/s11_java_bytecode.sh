#!/usr/bin/env bash
# 11 Java bytecode from a Kali terminal: unzip the jar, javap -c shows check() and the static initializer.
# (jadx-gui / jd-gui / CFR give Java source, javap ships with every JDK.)
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=11; rm -rf /tmp/j$N; mkdir -p /tmp/j$N; cd /tmp/j$N
unzip -q -o "$OLDPWD/../public/$N/checker.jar"; ls
javap -c -p -constants Checker 2>/dev/null > checker.txt
awk '/static boolean check/,/ireturn/' checker.txt | grep -E 'iconst_3|imul|iadd|bipush|ixor' | head -6
# static {} : newarray, then (dup, index, value, iastore) per element -> take every value push before an iastore
awk '/static \{\};/,0' checker.txt | grep -B1 iastore | grep -oP '(bipush|sipush|iconst_)\s*\K-?\d+' > data.txt
echo "[*] $(wc -l < data.txt) array values"
awk '{ printf "%c", int(((xor($1, 85)) - (NR - 1)) / 3) } END { print "" }' data.txt | tee /tmp/r$N
java -jar "$OLDPWD/../public/$N/checker.jar" "$(cat /tmp/r$N)" 2>/dev/null
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
