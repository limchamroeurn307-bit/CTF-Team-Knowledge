#!/usr/bin/env bash
# 40 Many-time pad: 21 lines share one keystream. Per column, pick the key byte that makes the column look like
# lowercase English; then fix the first columns with the crib 'flag: FLAG{'. Tools like mtp help interactively.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
python3 - ../public/40/messages.txt <<'PY' | tee /tmp/pt.txt
import sys
cts = [bytes.fromhex(l) for l in open(sys.argv[1]).read().split()]
F = b" etaoinshrdlcumwfgypbvkjxqz"
score = lambda b: 30 - F.index(b) if b in F else (1 if 32 <= b < 127 else -50)
ks = bytearray(max(range(256), key=lambda k: sum(score(c[i] ^ k) for c in cts if len(c) > i))
               for i in range(max(map(len, cts))))
crib = b"flag: FLAG{"
li = max(range(len(cts)), key=lambda l: sum(score(c[j] ^ cts[l][j] ^ crib[j]) for c in cts for j in range(len(crib))))
ks[:len(crib)] = bytes(a ^ b for a, b in zip(cts[li], crib))
for c in cts:
    print(bytes(a ^ b for a, b in zip(c, ks)).decode(errors="replace"))
PY
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
