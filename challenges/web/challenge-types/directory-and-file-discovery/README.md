# Directory and File Discovery

> **Category:** Web · Recon · **Difficulty:** Beginner · **Lab demo:** `solves/s02_dirs.py` (verified ✔)
> **Related:** [01 Structure](../../challenge-types/website-structure-discovery/README.md) · [41 Deployment misconfig](../../challenge-types/container-and-deployment-misconfiguration/README.md)
> **Practice first:** exercise W02 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview
- **What:** Guessing paths with a wordlist (plus extensions) and reading the server's status codes to find files and folders that are neither linked nor advertised.
- **Objective:** Locate backups (`.bak`, `.zip`, `.sql`), admin panels, old versions, debug endpoints, and exposed config.
- **Concepts:** Status code semantics, soft-404s, extension and backup conventions, wordlist choice.
- **Why organisers use it:** It tests whether you can read server behaviour instead of trusting the UI, and whether you pick the right wordlist rather than brute-forcing blindly.
- **Difficulty:** Beginner. Intermediate when soft-404s or rate limits are involved.

## Recognition
- **Descriptions:** "The developer left a backup somewhere", "Old files are never really deleted", "I always forget to clean up", "Find the admin panel".
- **Title clues:** *backup*, *leftover*, *forgotten*, *old*, *dusty*, *bak*, *~*.
- **Signals:** A `/backup/` or `/admin/` that returns **403** (exists but listing denied); `.php` pages suggesting `.php.bak` copies; a robots-free site with nothing visible.
- **Command output:** `ffuf` shows a few results that are not your baseline size; one is 403, others 200.
- **Different from [01](../../challenge-types/website-structure-discovery/README.md):** nothing tells you the path; you infer it.

## Prerequisites
- **Essential**
  - **Status codes as evidence:** 404 = doesn't exist. **403 = exists**, you just can't list or read it. 401 = needs credentials. 301 to a trailing-slash URL = it's a directory. 405 = exists but wants another method. 500 = your input reached code.
  - **Soft-404:** a server that returns 200 with a "not found" page for everything. You must filter by size or words.
- **Helpful**
  - Editor and backup leftovers: `file.php~`, `.file.php.swp` (vim), `file.php.bak`, `file.php.old`, `#file.php#` (emacs), `file.zip`, `site.tar.gz`, `db.sql`.
  - Version control and config: `.git/`, `.svn/`, `.hg/`, `.DS_Store` (lists folder contents), `.env`, `web.config`, `config.php.bak`.
- **Advanced**
  - **Recursive discovery:** fuzz inside every 403/200 directory.
  - Parameter discovery (`?debug=1`, `?admin=true`) with ffuf and Arjun.
  - Wordlist building from the site's own words (`cewl http://t -w custom.txt`).

## Tools
| Tool | Use here | Command | Common mistake |
|---|---|---|---|
| ffuf | Fast fuzzing | `ffuf -u http://t/FUZZ -w common.txt -e .bak,.old,.zip -fc 404` | Not filtering soft-404 size (`-fs`) |
| gobuster | Same; simple output | `gobuster dir -u http://t -w common.txt -x bak,zip` | Aborts on wildcard 200s; use `--exclude-length` |
| feroxbuster | Recursive by default | `feroxbuster -u http://t -w common.txt` | Huge output; add `--depth 2` |
| `directory_enum_helper.py` | Calibrated scan, 403 recursion, backup variants | `python3 directory_enum_helper.py http://t/ --builtin --depth 2` | Small built-in list; use `-w` for depth |
| SecLists | Wordlists | `/usr/share/seclists/Discovery/Web-Content/` | Starting with a 1M-line list on a slow CTF box |

Wordlist order: `common.txt` (4.7k) → `raft-small-words.txt` → `raft-medium-directories.txt`. Add `quickhits.txt` for config and backup leaks.

### Scripts and automation
**`challenges/web/scripts/directory_enum_helper.py`**
- **Purpose:** content discovery that automates the human follow-ups: soft-404 calibration (a random path's status and size are hidden from results), recursion into 401/403 directories, and a backup-variant pass (`.bak`, `.old`, `~`, `.swp`, `.zip` …) on every file found.
- **Dependencies:** `requests`. **Install:** `pip install requests`.
- **Run:** `python3 directory_enum_helper.py URL (-w LIST | --builtin) [-x .php,.bak] [-t 10] [--depth 2] [--codes 200,301,403] [--no-backups]`
- **Example output** (real run against the lab, saved in `challenges/web/scripts/lab/results/tool_directory_enum_helper.txt`; wordlist: admin, backup, staging-portal-7f3a, robots.txt, db.sql, old):
  ```text
  $ python3 directory_enum_helper.py http://localhost:5000/ -w dirs.txt -x .bak --depth 2
  [i] baseline for missing paths: [(404, 207)] (results matching these are hidden)
  [i] scanning http://localhost:5000/ (6 words, depth 0)
    403       9  http://localhost:5000/backup/   [forbidden: EXISTS, try files inside]
    200      79  http://localhost:5000/staging-portal-7f3a/   [OK]
    200     109  http://localhost:5000/robots.txt   [OK]
  [i] scanning http://localhost:5000/backup/ (6 words, depth 1)
    200      66  http://localhost:5000/backup/db.sql.bak   [OK]
  [i] scanning http://localhost:5000/staging-portal-7f3a/ (6 words, depth 1)
  [i] backup-variant pass on 2 file hit(s)
  [i] done: 4 hit(s)
  ```
- **Limitations:** single-host, no rate-limit back-off; for wordlists over ~20k use ffuf.
- **Errors:** network failures per URL are skipped silently; a bad wordlist path exits with a clear message.

## Solving workflow
1. **Calibrate.** *Run:* `curl -s -o /dev/null -w '%{http_code} %{size_download}\n' http://t/doesnotexist123`. *Why:* tells you what "missing" looks like. *Interpret:* `404 <size>` is normal; `200 <size>` means soft-404, so filter that size.
2. **Directory pass.** *Run:* `ffuf -u http://t/FUZZ/ -w common.txt -mc all -fc 404` (note the trailing slash). *Expect:* a handful of hits. *Interpret:* 403/401 means it exists; 301 means it's a directory without the slash.
3. **File pass with extensions** matching the stack (from banners): `-e .php,.bak,.old,.txt,.zip,.sql` for PHP; `.py,.bak,.env` for Python; `.js,.json,.map` for Node.
4. **Recurse into every 403/200 directory.** *Why:* a 403 on `/backup/` is the server confirming the folder exists while hiding its listing. The files inside may be readable.
5. **Backup variants of every real file** you know (index.php → index.php.bak, .index.php.swp, index.php~).
6. **Read each hit.** For archives: download and `unzip -l`. For SQL dumps: grep for `INSERT`, `flag` and password hashes.
7. **If nothing:** bigger list; then vhosts; then parameters; then reconsider. The bug may not be a hidden file at all.

## Worked example (verified in the local lab)
**Challenge (fictional):** *"Our sysadmin swears the database backups are 'protected'. Flag format `FLAG{...}`."* Target: `http://localhost:5000/`.

**Vulnerable configuration:** the folder denies listing, but the file inside is served:
<!-- BEGIN lab-source routes/recon.py:backup_dir -->
_Vulnerable code: `challenges/web/scripts/lab/routes/recon.py`_

```python
@bp.get("/backup/")
def backup_dir():
    return "Forbidden", 403          # exists but listing denied
```
<!-- END lab-source routes/recon.py:backup_dir -->
<!-- BEGIN lab-source routes/recon.py:backup_file -->
_Vulnerable code: `challenges/web/scripts/lab/routes/recon.py`_

```python
@bp.get("/backup/db.sql.bak")
def backup_file():
    return Response(f"-- dump\nINSERT INTO secrets VALUES ('{FLAGS['02']}');\n", mimetype="text/plain")
```
<!-- END lab-source routes/recon.py:backup_file -->

**Solve script** (a two-pass mini-fuzzer, so the logic is visible):
<!-- BEGIN demo-code s02 -->
_File: `challenges/web/scripts/lab/solves/s02_dirs.py`_

```python
"""02 Directory and file discovery: small wordlist + extension list, read status codes."""
import requests
from common import BASE, step, find_flag, done

WORDS = ["admin", "backup", "old", "test", "uploads", "config", "db"]
EXTS = ["", ".bak", ".old", ".zip", ".sql", ".sql.bak", ".txt"]

step("Pass 1: directories (trailing slash)")
interesting = []
for w in WORDS:
    r = requests.get(f"{BASE}/{w}/", allow_redirects=False)
    if r.status_code != 404:
        print(f"    /{w}/  -> {r.status_code} ({len(r.content)} bytes)")
        interesting.append(w)

step("Pass 2: files inside non-404 directories (403 = exists, listing denied)")
flag = None
for d in interesting:
    for w in WORDS:
        for e in EXTS:
            path = f"/{d}/{w}{e}"
            r = requests.get(BASE + path, allow_redirects=False)
            if r.status_code != 404:
                print(f"    {path} -> {r.status_code} ({len(r.content)} bytes)")
                flag = flag or find_flag(r.text)
done(flag)
```
<!-- END demo-code s02 -->

**Actual output:**
<!-- BEGIN demo-output s02 -->
```text
$ python3 solves/s02_dirs.py
[*] Pass 1: directories (trailing slash)
    /backup/  -> 403 (9 bytes)
[*] Pass 2: files inside non-404 directories (403 = exists, listing denied)
    /backup/db.sql.bak -> 200 (66 bytes)
[+] FLAG: FLAG{403_means_it_exists}
```
<!-- END demo-output s02 -->

**Interpretation:** Pass 1 found exactly one non-404: `/backup/` → **403** (9 bytes). That's the server admitting the folder exists. Pass 2 fuzzed names inside it with backup extensions and `db.sql.bak` returned 200 with an SQL dump containing the flag.

**Same result with the toolkit:** `python3 directory_enum_helper.py http://localhost:5000/ -w words.txt -x .bak --depth 2` reports `403 /backup/` then `200 /backup/db.sql.bak` (checked in the toolkit tests).

**Why it works:** "Forbidden" on a directory usually means *directory listing* is disabled, not that the files inside are protected. Access control has to be per resource.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s02 -->
_File: `challenges/web/scripts/lab/solves/s02_dirs.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 02 Directory discovery from a Kali terminal: ffuf with dirb's common.txt (403 = exists), then backup names inside.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
T=http://localhost:5000
ffuf -s -u $T/FUZZ/ -w /usr/share/dirb/wordlists/common.txt -mc 200,301,401,403 | head -5
printf '%s\n' db backup config site data dump > /tmp/wk/w02.words
ffuf -s -u $T/backup/FUZZ -w /tmp/wk/w02.words:FUZZ -e .bak,.old,.zip,.sql,.sql.bak,.txt -mc 200 | tee /tmp/wk/w02.hits
for f in $(cat /tmp/wk/w02.hits); do curl -s "$T/backup/$f"; done | tee /tmp/wk/w02 | head -3
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w02 | head -1)"
```
<!-- END demo-kali s02 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s02 -->
```text
$ bash solves/s02_dirs.sh
backup
db.sql.bak
-- dump
INSERT INTO secrets VALUES ('FLAG{403_means_it_exists}');
[+] FLAG: FLAG{403_means_it_exists}
```
<!-- END demo-kali-output s02 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends
- **Treating 403 as a dead end.** It's the best hit you can get: fuzz inside it.
- **No extensions.** Backups are almost always `name.ext.bak`, not `name.bak`.
- **Soft-404 flood.** Hundreds of 200s of identical size: filter with `-fs SIZE` or `-fw WORDS`.
- **Wrong case.** On Linux servers `Backup` ≠ `backup`. Lowercase lists catch most things, but try capitalised forms if the site uses them.
- **Rate limits / bans:** many CTFs cap requests. Use `-t 10 -rate 50` and read the rules.
- **Dead end signal:** `common.txt` + `raft-small` with the right extensions found nothing after recursion. Move on to parameters, vhosts or a different bug class.

### Advanced techniques and variations
- **`.DS_Store` parsing:** if `/.DS_Store` exists, parse it (`ds_store_exp`, `python-dsstore`) to get the folder listing for free.
- **IIS short names** (`~1`): `shortscan` enumerates 8.3 filenames on Windows targets.
- **Status-code differential for auth:** `/admin` 302→login but `/admin/` 200 means routing quirks.
- **Fuzz HTTP methods on hits:** `405` → try `POST`, `PUT`, `OPTIONS` (see [06](../../challenge-types/http-request-and-response-analysis/README.md)).
- **Recursion budget:** limit depth to 2 and only recurse into 403/401/200 directories.

## Quick reference
| | |
|---|---|
| **Recognise** | "backup", "forgot to delete", 403 directories, nothing linked |
| **First 3 actions** | Calibrate a random path · `ffuf -u http://t/FUZZ/ -w common.txt -fc 404` · fuzz inside 403s with `-e .bak,.zip,.sql,.old` |
| **Tools** | ffuf, directory_enum_helper.py, SecLists |
| **Key commands** | `ffuf -u http://t/FUZZ -w common.txt -e .bak,.old,.zip,.sql,.txt -mc all -fc 404 -fs <soft404>` |
| **Next steps** | archives → unzip & grep · `.git` → [41](../../challenge-types/container-and-deployment-misconfiguration/README.md) · admin panel → [25](../../challenge-types/broken-access-control/README.md) |
| **Pitfalls** | 403 ignored, no extensions, unfiltered soft-404s, rate-limit bans |
