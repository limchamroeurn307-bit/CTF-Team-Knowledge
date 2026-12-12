#!/usr/bin/env bash
# 02 Metadata from a Kali terminal: exiftool with every group, then grep the interesting fields.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exiftool -a -G1 ../public/02/photo.jpg | grep -Ei 'make|model|artist|description|comment|date' | tee /tmp/f02
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f02 | head -1)"
