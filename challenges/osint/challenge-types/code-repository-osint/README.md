# Code repository OSINT (commit metadata)

> **Category:** OSINT · Identity · **Difficulty:** Beginner · **Owner:** all · **Lab demo:** `solves/s02_git_identity.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Username enumeration across platforms](../username-enumeration/README.md)
> **Practice first:** exercise O02 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Public repositories expose author names, emails, time zones and habits in commit metadata, even when the profile uses a pseudonym.
- **Objective:** Link a handle to other identities (name, email, other accounts) with evidence.
- **Concepts:** Git author vs committer, `.patch` view of commits, noreply emails, time zones.
- **Typical difficulty:** Beginner.

## Recognition

- The target is a developer/handle with GitHub/GitLab activity.
- Challenges about *who wrote this tool*, *real name of*, *email of*.

## Prerequisites

- `git log --format='%an <%ae> %ad'` shows every identity used.
- On GitHub, appending `.patch` to a commit URL shows the author email.
- Only research what the challenge is about. Don't contact, follow or interact with real people; record sources as you go.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| git | Clone and read the full history | `git log --all --format='%h %an <%ae> %ad %s'` |
| GitHub search | Code, commits, users | `author-email:` / `user:` qualifiers |
| gitleaks / trufflehog | Secrets in history | `gitleaks detect -s repo -v` |

### Scripts and automation

- `challenges/osint/scripts/evidence_logger.py add URL 'note' --file saved.png` (timestamped evidence log with hashes; `md` exports a table)
- `challenges/osint/scripts/username_variants.py "First Last" --urls` (handle candidates + profile URLs; makes no requests) to pivot from a discovered name

## Solving workflow

1. Clone the repository (all branches).
2. List all author/committer identities with dates; note time zones.
3. Find the odd identity (real name, personal email) and corroborate (same files, adjacent times).
4. Pivot: search the name/email elsewhere; log every source.

## Worked example (verified in the local lab)

A tool repository where the author signs as `nightowl`; one commit was made with a different git identity.

Challenge files (`public/02/`): `README.txt`, `tool-repo`

<!-- BEGIN demo-code s02 -->
_File: `challenges/osint/scripts/lab/solves/s02_git_identity.py`_

```python
"""02 Code OSINT: commit metadata (author names/emails, times) can link a pseudonym to a real identity."""
import subprocess
from collections import Counter
from common import pub, step, show, done

repo = pub("02", "tool-repo")
step("All authors and committers in the history (GitHub shows the same data in the commit .patch view)")
log = subprocess.run(["git", "-C", str(repo), "log", "--all", "--format=%h|%an|%ae|%ad|%s", "--date=iso"],
                     capture_output=True, text=True).stdout.strip().splitlines()
for l in log:
    print("    " + l)
ids = Counter((l.split("|")[1], l.split("|")[2]) for l in log)
show("identities", dict(ids))
step("One commit, between two 'nightowl' commits on the same files and minutes apart, used a real name:")
odd = [l for l in log if "nightowl" not in l]
show("leak", odd)
name = odd[0].split("|")[1]
show("corroboration", "same repository, same files, 13 minutes before the next 'nightowl' commit")
done("FLAG{" + name.lower().replace(" ", "_") + "}")
```
<!-- END demo-code s02 -->

Output of the verified run:

<!-- BEGIN demo-output s02 -->
```text
$ python3 solves/s02_git_identity.py
[*] All authors and committers in the history (GitHub shows the same data in the commit .patch view)
    be450f6|nightowl|nightowl@users.noreply.example|2026-01-05 08:15:00 +0700|cleanup
    933d693|Dara Keo|dara.keo.dev@mail.example|2026-01-05 08:02:00 +0700|fix typo
    5c0f049|nightowl|nightowl@users.noreply.example|2026-01-04 23:40:00 +0700|add ports
    7b9559d|nightowl|nightowl@users.noreply.example|2026-01-03 22:10:00 +0700|initial scanner
    identities: {('nightowl', 'nightowl@users.noreply.example'): 3, ('Dara Keo', 'dara.keo.dev@mail.example'): 1}
[*] One commit, between two 'nightowl' commits on the same files and minutes apart, used a real name:
    leak: ['933d693|Dara Keo|dara.keo.dev@mail.example|2026-01-05 08:02:00 +0700|fix typo']
    corroboration: same repository, same files, 13 minutes before the next 'nightowl' commit
[+] FLAG: FLAG{dara_keo}
```
<!-- END demo-output s02 -->

**Why it works:** the leaked identity edits the same file minutes between two `nightowl` commits, which links them. In a real case, look for more corroboration before concluding.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s02 -->
_File: `challenges/osint/scripts/lab/solves/s02_git_identity.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 02 Commit metadata from a Kali terminal: every author identity with counts, then the odd one in context.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/02/tool-repo
git log --all --format='%an <%ae>' | sort | uniq -c | sort -rn
git log --all --format='%h %ad %an <%ae> %s' --date=iso --reverse -- README.md scan.py
name=$(git log --all --format='%an' | grep -v nightowl | head -1)
echo "[*] the only non-pseudonymous identity, editing the same files minutes before 'nightowl': $name"
echo "[+] FLAG: FLAG{$(tr 'A-Z ' 'a-z_' <<<"$name")}"
```
<!-- END demo-kali s02 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s02 -->
```text
$ bash solves/s02_git_identity.sh
3 nightowl <nightowl@users.noreply.example>
      1 Dara Keo <dara.keo.dev@mail.example>
7b9559d 2026-01-03 22:10:00 +0700 nightowl <nightowl@users.noreply.example> initial scanner
5c0f049 2026-01-04 23:40:00 +0700 nightowl <nightowl@users.noreply.example> add ports
933d693 2026-01-05 08:02:00 +0700 Dara Keo <dara.keo.dev@mail.example> fix typo
be450f6 2026-01-05 08:15:00 +0700 nightowl <nightowl@users.noreply.example> cleanup
[*] the only non-pseudonymous identity, editing the same files minutes before 'nightowl': Dara Keo
[+] FLAG: FLAG{dara_keo}
```
<!-- END demo-kali-output s02 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Only reading the web view of the latest commit.
- Concluding from one weak link (shared email providers, common names).

### Advanced techniques and variations

- Deleted repositories/forks still reachable via forks and GH Archive.
- Commit time zones and activity hours as profiling hints.

## Quick reference

| Clue / situation | First action |
|---|---|
| Pseudonymous developer | git log all identities |
| GitHub commit | Add `.patch` to the URL |
