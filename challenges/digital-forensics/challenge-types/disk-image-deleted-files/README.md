# Disk images and deleted files

> **Category:** Digital Forensics · Filesystems · **Difficulty:** Beginner → Intermediate · **Owner:** P1 · **Lab demo:** `solves/s12_deleted_files.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Timeline analysis](../timeline-analysis/README.md) · [File signatures and repairing headers](../file-signatures/README.md) · [Embedded and appended files (carving)](../embedded-files/README.md)
> **Practice first:** exercise F12 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Deleting a file usually removes only the directory entry or marks the inode free; the data blocks stay until overwritten. Filesystem tools (The Sleuth Kit, Autopsy) list deleted entries and read their data.
- **Objective:** List deleted files and recover their content without mounting the image.
- **Concepts:** Partitions (mmls), inodes, directory entries, unallocated space, carving.
- **Typical difficulty:** Beginner → Intermediate.

## Recognition

- `.img`, `.dd`, `.E01`, `.vmdk` files; `file` says *ext2 filesystem data*, *DOS/MBR boot sector*, *NTFS*.
- Story mentions deleting, wiping or formatting.

## Prerequisites

- Whole disk → `mmls` gives partition offsets (use `-o OFFSET` with the other tools).
- ext2 keeps block pointers of deleted inodes; ext3/4 zero them (then carve or use the journal); NTFS keeps MFT records.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| The Sleuth Kit | Filesystem analysis without mounting: fls, istat, icat, tsk_recover, mactime | `fls -r -d -p disk.img` · `icat disk.img INODE` |
| Autopsy | GUI on top of The Sleuth Kit | New case → add data source |
| foremost / photorec | Carve by signature when metadata is gone | `photorec disk.img` |
| debugfs / ntfsundelete / extundelete | Filesystem-specific recovery | `extundelete --restore-all disk.img` |

### Scripts and automation

- `challenges/digital-forensics/scripts/carve.py file -x out/` (signature scan + extraction, like binwalk -e)
- `challenges/shared/scripts/flag_search.py <file or folder> -r` (flag in plain/encoded form anywhere)

## Solving workflow

1. Hash the image; `mmls` for partitions, `fsstat` for the filesystem.
2. `fls -r -d -p` for deleted entries (or `fls -r` and look for `*`).
3. `istat` the inode, `icat` the data (or `tsk_recover -e` everything).
4. If metadata is gone: carve unallocated space (`blkls` + foremost).

**If that fails:**
- Overwritten names → `fls` shows `$OrphanFiles`; check those inodes.
- Encrypted volumes (LUKS, BitLocker) → need the key/password first.

## Worked example (verified in the local lab)

`disk.img`: an ext2 USB-stick image where `secret/plan.txt` was deleted.

Challenge files (`public/12/`): `README.txt`, `disk.img`

<!-- BEGIN demo-code s12 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s12_deleted_files.py`_

```python
"""12 Deleted file on a disk image: Sleuth Kit's fls lists directory entries (deleted ones marked *), icat
reads an inode's data blocks, which ext2 leaves in place after deletion."""
import re
from common import pub, sh, step, show, done, find_flag

img = pub("12", "disk.img")
show("fsstat", " | ".join(l for l in sh(f"fsstat {img}").splitlines() if re.match(r"(File System Type|Volume Name|Last Written)", l)))
step("fls -r: full listing (deleted entries carry '*')")
print("    " + sh(f"fls -r {img}").strip().replace("\n", "\n    "))
deleted = sh(f"fls -r -d -p {img}")
show("fls -r -d -p (deleted only, full paths)", deleted.strip())
ino = re.search(r"\* (\d+)(?:\(realloc\))?:\s+(\S+plan\.txt)", deleted).group(1)
step(f"istat {ino}: not allocated, but its block pointers are still there")
print("    " + "\n    ".join(l for l in sh(f"istat {img} {ino}").splitlines() if re.match(r"(Not Allocated|size|File Modified|Direct Blocks)", l) or l.strip().isdigit()))
data = sh(f"icat {img} {ino}")
show("icat", data.strip())
step("bash_history agrees: the user deleted it")
show(".bash_history", sh(f"icat {img} $(fls -r {img} | grep -oP '(\\d+)(?=:\\s+\\.bash_history)')").split())
done(find_flag(data))
```
<!-- END demo-code s12 -->

Output of the verified run:

<!-- BEGIN demo-output s12 -->
```text
$ python3 solves/s12_deleted_files.py
fsstat: File System Type: Ext2 | Volume Name: evidence | Last Written at: 2026-03-14 07:00:00 (+07)
[*] fls -r: full listing (deleted entries carry '*')
    d/d 12:	home
    + d/d 13:	maria
    ++ d/d 14:	projects
    +++ r/r 18:	todo.md
    ++ d/d 15:	secret
    +++ r/r * 19:	plan.txt
    ++ r/r 16:	notes.txt
    ++ r/r 17:	.bash_history
    d/d 11:	lost+found
    V/V 2049:	$OrphanFiles
    fls -r -d -p (deleted only, full paths): r/r * 19:	home/maria/secret/plan.txt
[*] istat 19: not allocated, but its block pointers are still there
    Not Allocated
    size: 71
    File Modified:	2026-03-14 16:10:00 (+07)
    Direct Blocks:
    569 
    icat: Meeting point: old harbour, 23:00
Code word: FLAG{deleted_is_not_gone}
[*] bash_history agrees: the user deleted it
    .bash_history: ['ls', 'cd', 'projects', 'vim', 'plan.txt', 'rm', '-f', 'secret/plan.txt', 'history', '-c']
[+] FLAG: FLAG{deleted_is_not_gone}
```
<!-- END demo-output s12 -->

**Why it works:** the directory entry is marked deleted, but the inode still points at the data blocks, so `icat` returns the full file.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s12 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s12_deleted_files.sh` (run from `solves/`)_

```bash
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
```
<!-- END demo-kali s12 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s12 -->
```text
$ bash solves/s12_deleted_files.sh
File System Type: Ext2
Volume Name: evidence
d/d 12:	home
+ d/d 13:	maria
++ d/d 14:	projects
+++ r/r 18:	todo.md
++ d/d 15:	secret
+++ r/r * 19:	plan.txt
++ r/r 16:	notes.txt
++ r/r 17:	.bash_history
d/d 11:	lost+found
V/V 2049:	$OrphanFiles
r/r * 19:	home/maria/secret/plan.txt
Not Allocated
size: 71
File Modified:	2026-03-14 16:10:00 (+07)
Inode Modified:	2026-03-14 16:10:00 (+07)
Meeting point: old harbour, 23:00
Code word: FLAG{deleted_is_not_gone}
[+] FLAG: FLAG{deleted_is_not_gone}
```
<!-- END demo-kali-output s12 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Mounting the evidence read-write (changes timestamps).
- Forgetting `-o` partition offsets on a full-disk image.

### Advanced techniques and variations

- File slack and unallocated space (`blkls -A`).
- NTFS: `$MFT` parsing (MFTECmd/analyzeMFT), alternate data streams.

## Quick reference

| Clue / situation | First action |
|---|---|
| `file`: filesystem image | fls -r -d -p → icat |
| Full disk image | mmls, then -o OFFSET |
