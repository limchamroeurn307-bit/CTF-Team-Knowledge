#!/usr/bin/env bash
# 05 Columnar transposition on Kali: confirm English letter counts, then try every width/column order.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/05
echo "[*] letter counts look English (E/T/A/O on top) -> letters moved, not replaced:"
tr -cd 'a-zA-Z' < $P/ciphertext.txt | fold -w1 | tr 'A-Z' 'a-z' | sort | uniq -c | sort -rn | head -5 | tr '\n' ' '; echo
python3 - "$P/ciphertext.txt" <<'PY' | tee /tmp/c05.txt
import itertools, sys
ct = open(sys.argv[1]).read().strip()
for w in range(2, 9):                                   # width = number of columns
    n, full = len(ct), len(ct) % w or w
    for order in itertools.permutations(range(w)):      # order in which columns were read out
        cols, pos = {}, 0
        for c in order:
            ln = n // w + (1 if c < (n % w) else 0)
            cols[c], pos = ct[pos:pos + ln], pos + ln
        pt = "".join(cols[c][r] for r in range(n // w + 1) for c in range(w) if r < len(cols[c]))
        if pt.startswith(("FLAG{",)) or "FLAG{" in pt and pt.count("_") > 5 and "}" in pt[pt.index("FLAG{"):]:
            print(f"width {w} order {order}: {pt}")
PY
echo "[+] FLAG: $(grep -o 'FLAG{[^}]*}' /tmp/c05.txt | head -1)"
