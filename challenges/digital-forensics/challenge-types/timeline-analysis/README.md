# Timeline analysis

> **Category:** Digital Forensics · Filesystems · **Difficulty:** Intermediate · **Owner:** P1 · **Lab demo:** `solves/s21_timeline.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Disk images and deleted files](../disk-image-deleted-files/README.md) · [Log analysis (authentication logs)](../log-analysis/README.md) · [Web server access logs](../web-server-logs/README.md)
> **Practice first:** exercise F21 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Putting every timestamp (file MAC times, logs, registry, browser history) on one timeline shows what happened in what order around an incident.
- **Objective:** Build a timeline, filter the incident window and read the events in order.
- **Concepts:** MAC(B) times, bodyfile format, mactime, super-timelines (plaso), time zones.
- **Typical difficulty:** Intermediate.

## Recognition

- Questions with 'when', 'in what order', or a known incident window.
- Disk images plus logs from the same system.

## Prerequisites

- m = modified, a = accessed, c = inode changed, b = born (created; not on ext2/3).
- Always work in UTC and note the source time zone.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| The Sleuth Kit | Filesystem analysis without mounting: fls, istat, icat, tsk_recover, mactime | `fls -r -d -p disk.img` · `icat disk.img INODE` |
| plaso (log2timeline + psort) | Super-timeline from many artefact types (not run here) | `log2timeline.py tl.plaso disk.img; psort.py -o l2tcsv tl.plaso` |
| Timeline Explorer | Filter big CSV timelines on Windows | GUI |

### Scripts and automation

- `challenges/shared/scripts/flag_search.py <file or folder> -r` (flag in plain/encoded form anywhere)

## Solving workflow

1. Create a bodyfile (`fls -r -m /`).
2. Run `mactime` with UTC and a date range.
3. Read the files active in that window (icat by inode) and correlate with logs.
4. Add other sources (plaso) when the question spans artefacts.

**If that fails:**
- Timestamps were tampered with (timestomping) → compare $STANDARD_INFORMATION vs $FILE_NAME on NTFS, or ctime on Linux.
- No filesystem image → logs and metadata only.

## Worked example (verified in the local lab)

`server.img`: a web server's ext2 image. Between 02:10 and 02:20 UTC the intruder left several tiny hidden files with random names.

Challenge files (`public/21/`): `README.txt`, `server.img`

<!-- BEGIN demo-code s21 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s21_timeline.py`_

```python
"""21 Timeline: fls -m builds a bodyfile of every file's MAC times, mactime sorts it; filter the intruder's
window, then read the files in time order (icat by inode)."""
import csv
import io
from common import pub, sh, step, show, done, find_flag

img = pub("21", "server.img")
body = sh(f"fls -r -m / {img}")
show("bodyfile lines", len(body.splitlines()))
step("mactime -d (CSV), UTC, only 2026-03-14 02:10 - 02:20")
tl = sh(f"fls -r -m / {img} | mactime -b - -d -y -z UTC 2026-03-14T02:10:00..2026-03-14T02:20:00 2>/dev/null")   # newer Perl prints deprecation warnings
rows = [r for r in csv.DictReader(io.StringIO(tl)) if r["Type"].startswith("m") and r["Mode"].startswith("r")]
out = ""
for r in rows:
    piece = sh(f"icat {img} {r['Meta'].split('-')[0]}")
    out += piece
    print(f"    {r['Date']}  inode {r['Meta']:4} {r['File Name']:24} {piece!r}")
show("joined in time order", out)
done(find_flag(out))
```
<!-- END demo-code s21 -->

Output of the verified run:

<!-- BEGIN demo-output s21 -->
```text
$ python3 solves/s21_timeline.py
bodyfile lines: 56
[*] mactime -d (CSV), UTC, only 2026-03-14 02:10 - 02:20
    2026-03-14T02:11:13Z  inode 61   /var/lib/.6b01a1         'FLAG{m'
    2026-03-14T02:11:53Z  inode 64   /var/run/.7aa654         'actime'
    2026-03-14T02:12:50Z  inode 63   /var/log/.cecf8a         '_puts_'
    2026-03-14T02:13:37Z  inode 62   /var/lib/.814d31         'it_in_'
    2026-03-14T02:14:08Z  inode 65   /var/spool/.c9d4d0       'order}'
    joined in time order: FLAG{mactime_puts_it_in_order}
[+] FLAG: FLAG{mactime_puts_it_in_order}
```
<!-- END demo-output s21 -->

**Why it works:** sorting by modification time is the only way to order the fragments; mactime gives that order directly.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s21 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s21_timeline.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 21 Timeline with The Sleuth Kit: fls -r -m / writes a bodyfile, mactime sorts it (CSV, UTC, date range),
# icat reads each file of the intruder's window in time order.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=21; I=../public/$N/server.img
fls -r -m / $I > /tmp/body$N; echo "[*] bodyfile: $(wc -l < /tmp/body$N) entries"
mactime -b /tmp/body$N -d -y -z UTC 2026-03-14T02:10:00..2026-03-14T02:20:00 2>/dev/null | tee /tmp/tl$N
awk -F, 'NR > 1 && $4 ~ /^r/ {print $7}' /tmp/tl$N | while read -r ino; do icat $I $ino; done | tee /tmp/f$N; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f$N | head -1)"
```
<!-- END demo-kali s21 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s21 -->
```text
$ bash solves/s21_timeline.sh
[*] bodyfile: 56 entries
Date,Size,Type,Mode,UID,GID,Meta,File Name
2026-03-14T02:11:13Z,6,mac.,r/rrw-r--r--,0,0,61,"/var/lib/.6b01a1"
2026-03-14T02:11:53Z,6,mac.,r/rrw-r--r--,0,0,64,"/var/run/.7aa654"
2026-03-14T02:12:50Z,6,mac.,r/rrw-r--r--,0,0,63,"/var/log/.cecf8a"
2026-03-14T02:13:37Z,6,mac.,r/rrw-r--r--,0,0,62,"/var/lib/.814d31"
2026-03-14T02:14:08Z,6,mac.,r/rrw-r--r--,0,0,65,"/var/spool/.c9d4d0"
FLAG{mactime_puts_it_in_order}
[+] FLAG: FLAG{mactime_puts_it_in_order}
```
<!-- END demo-kali-output s21 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Mixing local time and UTC.
- Sorting by name or inode instead of time.

### Advanced techniques and variations

- Super-timelines with plaso, then filter by source type.
- MFT/USN journal timelines on NTFS.

## Quick reference

| Clue / situation | First action |
|---|---|
| 'In what order' | fls -m \| mactime -z UTC RANGE |
