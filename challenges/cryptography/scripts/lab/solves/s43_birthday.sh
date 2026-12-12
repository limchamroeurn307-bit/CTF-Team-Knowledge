#!/usr/bin/env bash
# 43 Birthday attack on a 32-bit hash: python3 hashes random inputs until two first-4-byte prefixes match
# (about 2^16 tries), then the pair goes to the service over ncat.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
read -r M1 M2 < <(python3 - <<'PY'
import hashlib, random, sys
rnd = random.Random(43)          # seeded only for a reproducible demo; os.urandom works the same
seen, n = {}, 0
while True:
    m = rnd.randbytes(8); h = hashlib.sha256(m).digest()[:4]; n += 1
    if h in seen and seen[h] != m:
        print(f"    {n:,} tries, prefix {h.hex()}", file=sys.stderr); print(seen[h].hex(), m.hex()); break
    seen[h] = m
PY
)
coproc NC { ncat 127.0.0.1 6043; }
exec {IN}<&"${NC[0]}" {OUT}>&"${NC[1]}"
read -t 5 -r _ <&$IN
echo "    check: $(printf %s $M1 | xxd -r -p | sha256sum | cut -c1-8) = $(printf %s $M2 | xxd -r -p | sha256sum | cut -c1-8)"
printf 'submit %s %s\n' $M1 $M2 >&$OUT; read -t 5 -r R <&$IN
echo "    $R" | tee /tmp/pt.txt
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
