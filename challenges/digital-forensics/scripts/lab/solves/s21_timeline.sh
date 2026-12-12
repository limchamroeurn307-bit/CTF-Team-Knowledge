#!/usr/bin/env bash
# 21 Timeline with The Sleuth Kit: fls -r -m / writes a bodyfile, mactime sorts it (CSV, UTC, date range),
# icat reads each file of the intruder's window in time order.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=21; I=../public/$N/server.img
fls -r -m / $I > /tmp/body$N; echo "[*] bodyfile: $(wc -l < /tmp/body$N) entries"
mactime -b /tmp/body$N -d -y -z UTC 2026-03-14T02:10:00..2026-03-14T02:20:00 2>/dev/null | tee /tmp/tl$N
awk -F, 'NR > 1 && $4 ~ /^r/ {print $7}' /tmp/tl$N | while read -r ino; do icat $I $ino; done | tee /tmp/f$N; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f$N | head -1)"
