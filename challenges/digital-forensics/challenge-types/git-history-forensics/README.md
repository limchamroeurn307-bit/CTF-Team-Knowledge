# Git history forensics

> **Category:** Digital Forensics · System artifacts · **Difficulty:** Beginner · **Owner:** P1 · **Lab demo:** `solves/s10_git_history.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Log analysis (authentication logs)](../log-analysis/README.md)
> **Practice first:** exercise F10 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** A repository (or a `.git` folder) where a secret was committed and later removed: git keeps every version.
- **Objective:** Find the commit that contained the secret.
- **Concepts:** Commits, diffs, branches, reflog, stash, dangling objects.
- **Typical difficulty:** Beginner.

## Recognition

- A `.git` directory in the challenge files (or exposed on a web server: see web *deployment misconfiguration*).
- Commit messages like *remove password*, *oops*, *cleanup*.

## Prerequisites

- `git log -p --all` shows every change on every branch.
- Removed branches/commits may survive in `reflog`, `stash`, or as dangling objects (`git fsck --lost-found`).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| git | History, diffs, all refs | `git log -p --all`; `git reflog`; `git stash list`; `git fsck --lost-found` |
| trufflehog / gitleaks | Scan history for secrets | `gitleaks detect -s repo -v` |
| git-dumper | Download an exposed .git from a website | see web `git_dumper.py` |

### Scripts and automation

- web `challenges/web/scripts/git_dumper.py` (exposed .git over HTTP)
- `challenges/shared/scripts/flag_search.py <file or folder> -r` (flag in plain/encoded form anywhere) (on `.git/objects` after `git unpack-objects`)

## Solving workflow

1. `git log --oneline --all --graph`: read commit messages.
2. `git log -p --all` (or `-S secret` / `-G regex` to search changes).
3. Check reflog, stash, tags and dangling objects.
4. Record the commit hash and author/date for the writeup.

## Worked example (verified in the local lab)

A repo whose current `config.env` holds a placeholder; the history tells another story.

Challenge files (`public/10/`): `repo`

<!-- BEGIN demo-code s10 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s10_git_history.py`_

```python
"""10 Git history: a secret removed in a later commit is still in the history."""
from common import pub, workdir, copy, sh, step, show, done, find_flag

w = workdir()
repo = copy(pub("10", "repo"), w)
step("Current files show only a placeholder")
show("config.env", (repo / "config.env").read_text())
step("Full history with patches, all branches (git log -p --all)")
log = sh("git log --oneline --all", cwd=repo)
print("    " + log.strip().replace("\n", "\n    "))
patch = sh("git log -p --all -- config.env", cwd=repo)
removed = [l for l in patch.splitlines() if l.startswith("-DB_PASS") or l.startswith("+DB_PASS")]
print("    " + "\n    ".join(removed))
step("Also worth checking: git reflog, git stash list, git fsck --lost-found (dangling objects)")
done(find_flag(patch))
```
<!-- END demo-code s10 -->

Output of the verified run:

<!-- BEGIN demo-output s10 -->
```text
$ python3 solves/s10_git_history.py
[*] Current files show only a placeholder
    config.env: DB_USER=app
DB_PASS=${DB_PASS}
[*] Full history with patches, all branches (git log -p --all)
    1d41dd5 docs
    cb4fad4 remove hard-coded password
    43a5de6 add config
    338c6d1 initial app
    -DB_PASS=FLAG{git_never_forgets}
    +DB_PASS=${DB_PASS}
    +DB_PASS=FLAG{git_never_forgets}
[*] Also worth checking: git reflog, git stash list, git fsck --lost-found (dangling objects)
[+] FLAG: FLAG{git_never_forgets}
```
<!-- END demo-output s10 -->

**Why it works:** the commit *add config* introduced the real value and *remove hard-coded password* only replaced it; `git log -p` shows both versions.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s10 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s10_git_history.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 10 Git history from a Kali terminal: log of all branches, then the patches that touched config.env.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
W=$(mktemp -d); cp -r ../public/10/repo $W/; cd $W/repo
cat config.env
git log --oneline --all
git log -p --all -- config.env | grep -E '^(commit|[-+]DB_PASS)' | tee /tmp/f10
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f10 | head -1)"
```
<!-- END demo-kali s10 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s10 -->
```text
$ bash solves/s10_git_history.sh
DB_USER=app
DB_PASS=${DB_PASS}
1d41dd5 docs
cb4fad4 remove hard-coded password
43a5de6 add config
338c6d1 initial app
commit cb4fad49dc2bb7bd13f16e6baa57ece7a9e7ec13
-DB_PASS=FLAG{git_never_forgets}
+DB_PASS=${DB_PASS}
commit 43a5de636846bfa63154fff4f6f764897cf22b34
+DB_PASS=FLAG{git_never_forgets}
[+] FLAG: FLAG{git_never_forgets}
```
<!-- END demo-kali-output s10 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Looking only at the current files.
- Only `main`: use `--all`.
- Missing packed objects (run `git gc`-safe commands; don't delete .git/packs).

### Advanced techniques and variations

- Rewritten history (filter-branch) leaves objects in the reflog/packs until gc.
- Git objects are zlib-compressed: decompress them manually if the repo is broken.

## Quick reference

| Clue / situation | First action |
|---|---|
| `.git` present | `git log -p --all` |
| *remove password* commit | Look at its diff |
