#!/usr/bin/env bash
# 36 Time-seeded PRNG: date gives the day's epoch range (86,400 seeds); python3 replays random.Random(ts)
# until the generated IV equals the IV at the start of the file, then openssl decrypts with that key.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
P=../public/36
start=$(date -u -d 2026-11-20 +%s); end=$((start + 86399))
echo "    seeds $start..$end (2026-11-20 UTC)"
F=$(cat $P/backup.enc)
read -r ts KEY < <(python3 - $start $end "${F:0:32}" <<'PY'
import random, sys
a, b, iv = int(sys.argv[1]), int(sys.argv[2]), bytes.fromhex(sys.argv[3])
for ts in range(a, b + 1):
    r = random.Random(ts)
    key = r.randbytes(16)
    if r.randbytes(16) == iv:                     # same call order as encrypt_backup.py
        print(ts, key.hex()); break
PY
)
echo "    seed $ts = $(date -u -d @$ts '+%F %T') UTC, key $KEY"
printf %s "${F:32}" | xxd -r -p | openssl enc -d -aes-128-cbc -K "$KEY" -iv "${F:0:32}" | tee /tmp/pt.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
