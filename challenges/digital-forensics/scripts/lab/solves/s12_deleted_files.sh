#!/usr/bin/env bash
# 12 Deleted file with The Sleuth Kit: fsstat (what filesystem), fls -r -d -p (deleted entries), istat (inode
# details), icat (data). tsk_recover -e would copy out everything, deleted files included.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=12; I=../public/$N/disk.img
fsstat $I | grep -E 'File System Type|Volume Name'
fls -r $I
fls -r -d -p $I
ino=$(fls -r -d -p $I | grep -oP '\* \K\d+(?=.*plan\.txt)')
istat $I $ino | grep -E 'Allocated|size|Modified'
icat $I $ino | tee /tmp/f$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f$N | head -1)"
