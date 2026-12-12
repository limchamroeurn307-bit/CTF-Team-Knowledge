# Browser artifacts (SQLite history)

> **Category:** Digital Forensics · System artifacts · **Difficulty:** Beginner → Intermediate · **Owner:** P1 · **Lab demo:** `solves/s08_sqlite_history.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Log analysis (authentication logs)](../log-analysis/README.md) · [Git history forensics](../git-history-forensics/README.md)
> **Practice first:** exercise F08 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Browsers store history, downloads, cookies, form data and cache in SQLite databases and files in the user profile.
- **Objective:** Query the databases and reconstruct the user's activity.
- **Concepts:** SQLite, browser profile layout, timestamp formats (Chrome/WebKit 1601 epoch, Firefox PRTime).
- **Typical difficulty:** Beginner to Intermediate.

## Recognition

- Files named `History`, `places.sqlite`, `Cookies`, `Login Data`, `Web Data`, `formhistory.sqlite`.
- Disk images or user folders (`AppData/Local/Google/Chrome/User Data/Default`).

## Prerequisites

- `file X` → *SQLite 3.x database*.
- Chrome time: microseconds since 1601-01-01 UTC; Firefox: microseconds since 1970.
- Work on a copy and record hashes (`sha256sum`) of the original evidence.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| sqlite3 | Query any table | `sqlite3 History 'select url,title from urls'` |
| DB Browser for SQLite | GUI browsing | open the file |
| Hindsight / browser-history tools | Parse a whole Chrome profile into a timeline | `hindsight.py -i profile/` |

### Scripts and automation

- `challenges/shared/scripts/file_triage.py <file>` (real type by magic bytes, extension mismatch, next steps)
- `challenges/shared/scripts/flag_search.py <file or folder> -r` (flag in plain/encoded form anywhere) (search the whole profile folder)

## Solving workflow

1. Copy the database (with its `-wal` file if present) before opening.
2. List tables (`.tables`), then urls/visits/downloads.
3. Convert timestamps; sort into a timeline.
4. Decode suspicious parameters; check downloads and cookies.

**If that fails:**
- Deleted rows: carve the SQLite free pages (undark, sqlite-deleted-records-parser).
- Encrypted passwords/cookies need the OS key (DPAPI on Windows).

## Worked example (verified in the local lab)

A Chrome `History` database: four visited URLs, one with a long `note=` parameter.

Challenge files (`public/08/`): `History`

<!-- BEGIN demo-code s08 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s08_sqlite_history.py`_

```python
"""08 Browser artifacts: query Chrome's History (SQLite) for URLs, titles and visit times."""
import base64
import sqlite3
from datetime import datetime, timedelta
from common import pub, workdir, copy, step, show, done, find_flag

w = workdir()
db = copy(pub("08", "History"), w)             # never open the original evidence: browsers lock/modify it
con = sqlite3.connect(db)
step("Tables in the database")
show("tables", [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")])
step("URLs with readable timestamps (Chrome time = microseconds since 1601-01-01 UTC)")
rows = con.execute("SELECT url, title, visit_count, last_visit_time FROM urls ORDER BY last_visit_time").fetchall()
for url, title, count, t in rows:
    when = datetime(1601, 1, 1) + timedelta(microseconds=t)
    print(f"    {when:%Y-%m-%d %H:%M:%S}  x{count}  {title[:30]:30} {url}")
step("One URL carries a base64url parameter")
note = next(u for u, *_ in rows if "note=" in u).split("note=")[1]
dec = base64.urlsafe_b64decode(note + "=" * (-len(note) % 4))
show("decoded note", dec)
done(find_flag(dec))
```
<!-- END demo-code s08 -->

Output of the verified run:

<!-- BEGIN demo-output s08 -->
```text
$ python3 solves/s08_sqlite_history.py
[*] Tables in the database
    tables: ['urls', 'visits']
[*] URLs with readable timestamps (Chrome time = microseconds since 1601-01-01 UTC)
    2026-02-19 18:41:00  x1  how to hide files - Google Sea https://www.google.com/search?q=how+to+hide+files
    2026-02-19 18:42:00  x3  Today's news                   https://news.lab/today
    2026-02-19 18:43:00  x1  Paste 7f3a                     https://paste.lab/view?id=7f3a&note=RkxBR3ticm93c2Vyc19rZWVwX2FfZGlhcnl9
    2026-02-19 18:44:00  x9  Inbox                          https://mail.lab/inbox
[*] One URL carries a base64url parameter
    decoded note: b'FLAG{browsers_keep_a_diary}'
[+] FLAG: FLAG{browsers_keep_a_diary}
```
<!-- END demo-output s08 -->

**Why it works:** the `urls` table keeps the full URL; the parameter is base64url (no padding).

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s08 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s08_sqlite_history.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 08 Chrome History from a Kali terminal: sqlite3 on a copy, convert Chrome time in SQL, base64 -d the odd parameter.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
W=$(mktemp -d); cp ../public/08/History $W/; cd $W
sqlite3 History '.tables'
sqlite3 -separator ' | ' History "SELECT datetime(last_visit_time/1000000 - 11644473600, 'unixepoch'), visit_count, url FROM urls ORDER BY last_visit_time;"
note=$(sqlite3 History "SELECT url FROM urls WHERE url LIKE '%note=%';" | sed 's/.*note=//')
pad=$(( (4 - ${#note} % 4) % 4 )); [ $pad -gt 0 ] && note+=$(printf '=%.0s' $(seq $pad))
echo "$note" | tr -- '-_' '+/' | base64 -d | tee /tmp/f08; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f08 | head -1)"
```
<!-- END demo-kali s08 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s08 -->
```text
$ bash solves/s08_sqlite_history.sh
urls    visits
2026-02-19 18:41:00 | 1 | https://www.google.com/search?q=how+to+hide+files
2026-02-19 18:42:00 | 3 | https://news.lab/today
2026-02-19 18:43:00 | 1 | https://paste.lab/view?id=7f3a&note=RkxBR3ticm93c2Vyc19rZWVwX2FfZGlhcnl9
2026-02-19 18:44:00 | 9 | https://mail.lab/inbox
FLAG{browsers_keep_a_diary}
[+] FLAG: FLAG{browsers_keep_a_diary}
```
<!-- END demo-kali-output s08 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Opening the live database (it changes or is locked).
- Forgetting the WAL file (recent entries live there).
- Wrong epoch → wrong dates.

### Advanced techniques and variations

- Session/Tab restore files, cache entries, IndexedDB/LocalStorage (LevelDB).
- Firefox `places.sqlite` + `moz_historyvisits`.

## Quick reference

| Clue / situation | First action |
|---|---|
| `History` / `places.sqlite` | sqlite3: urls, visits, downloads |
| Big integer times | Convert from 1601 (Chrome) / 1970 (Firefox) epoch |
