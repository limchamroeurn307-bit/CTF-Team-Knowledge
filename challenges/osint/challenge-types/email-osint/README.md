# Email address OSINT

> **Category:** OSINT · Identity · **Difficulty:** Beginner · **Owner:** all · **Lab demo:** `solves/s09_email_osint.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Organisation reconnaissance](../organisation-recon/README.md) · [Username enumeration across platforms](../username-enumeration/README.md) · [Social media investigation](../social-media-investigation/README.md)
> **Practice first:** exercise O09 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** An email address links accounts across services: Gravatar hashes, breach data, registered-account checks, PGP keys, commit metadata. You can also go backwards: from a hash or a name to the address.
- **Objective:** Find or confirm the address behind an identity (or the identity behind an address).
- **Concepts:** Gravatar = md5(lowercase email), corporate address formats, account-existence checks.
- **Typical difficulty:** Beginner.

## Recognition

- Avatar URLs like `gravatar.com/avatar/<32 hex>`.
- A company name plus staff names; questions about 'the real email'.

## Prerequisites

- Only research what the challenge is about. Don't contact, follow or interact with real people; record sources as you go.
- Gravatar hashes are md5 (older) or sha256 (newer) of the trimmed, lowercased address.
- Common formats: first.last, flast, firstl, first.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| md5sum / sha256sum | Hash candidate addresses | `printf %s a@b.c \| md5sum` |
| holehe / epieos / ghunt | Which services an address is registered on (not run here) | `holehe a@b.c` |
| haveibeenpwned | Breaches an address appears in (not run here) | website/API |
| hunter.io / phonebook.cz | Company address formats (not run here) | search the domain |

### Scripts and automation

- `challenges/osint/scripts/username_variants.py "First Last" --urls` (handle candidates + profile URLs; makes no requests)
- `challenges/osint/scripts/evidence_logger.py add URL 'note' --file saved.png` (timestamped evidence log with hashes; `md` exports a table)

## Solving workflow

1. Collect names and the domain.
2. Generate candidates in common formats (and personal providers).
3. Check candidates offline first (hash matches), then with passive online tools.
4. Confirm with a second source (a commit, a document, a PGP key).

**If that fails:**
- No hash → look for the address format in public documents and web pages.
- Personal address → search engines with quotes, paste sites, code repositories.

## Worked example (verified in the local lab)

A forum user's avatar is a Gravatar URL; the company's staff list is public.

Challenge files (`public/09/`): `README.txt`, `forum_users.json`, `staff.txt`

<!-- BEGIN demo-code s09 -->
_File: `challenges/osint/scripts/lab/solves/s09_email_osint.py`_

```python
"""09 Email OSINT: a Gravatar URL contains md5(lowercase email). Generate the company's likely addresses
from the staff list and the usual formats, hash them, and match."""
import hashlib
import json
import re
from common import pub, step, show, done, find_flag

users = json.loads(pub("09", "forum_users.json").read_text())["users"]
target = re.search(r"avatar/([0-9a-f]{32})", next(u["avatar"] for u in users if u["name"] == "nightfox")).group(1)
show("nightfox gravatar hash", target)
names = re.findall(r"^([A-Z][a-z]+) ([A-Z][a-z]+) -", pub("09", "staff.txt").read_text(), re.M)
step("Candidates: first.last, flast, firstl, first, last.first, first_last @ lotus-trading.example")
fmts = ["{f}.{l}", "{f0}{l}", "{f}{l0}", "{f}", "{l}.{f}", "{f}_{l}"]
cands = [fm.format(f=f.lower(), l=l.lower(), f0=f[0].lower(), l0=l[0].lower()) + "@lotus-trading.example" for f, l in names for fm in fmts]
show("candidates", f"{len(cands)} addresses, e.g. {cands[:3]}")
hit = next(c for c in cands if hashlib.md5(c.encode()).hexdigest() == target)
show("match", hit)
done(find_flag("FLAG{" + hit + "}"))
```
<!-- END demo-code s09 -->

Output of the verified run:

<!-- BEGIN demo-output s09 -->
```text
$ python3 solves/s09_email_osint.py
nightfox gravatar hash: 04a65f907f3b13f9e5c1a06aca388028
[*] Candidates: first.last, flast, firstl, first, last.first, first_last @ lotus-trading.example
    candidates: 24 addresses, e.g. ['lina.sok@lotus-trading.example', 'lsok@lotus-trading.example', 'linas@lotus-trading.example']
    match: sophea.chan@lotus-trading.example
[+] FLAG: FLAG{sophea.chan@lotus-trading.example}
```
<!-- END demo-output s09 -->

**Why it works:** hashing every candidate address built from the staff names in six common formats finds the one whose md5 equals the avatar hash.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s09 -->
_File: `challenges/osint/scripts/lab/solves/s09_email_osint.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 09 Gravatar email lookup from a Kali terminal: jq gets the hash, bash builds candidate addresses from the staff
# list, md5sum finds the match. (Live: holehe / epieos / haveibeenpwned for an address; not run here.)
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/09
h=$(jq -r '.users[] | select(.name == "nightfox") | .avatar' $P/forum_users.json | grep -oP 'avatar/\K[0-9a-f]{32}'); echo "[*] hash $h"
grep -oP '^[A-Z][a-z]+ [A-Z][a-z]+(?= -)' $P/staff.txt | while read -r f l; do
  f=${f,,}; l=${l,,}
  for c in "$f.$l" "${f:0:1}$l" "$f${l:0:1}" "$f" "$l.$f" "${f}_$l"; do echo "$c@lotus-trading.example"; done
done > /tmp/c09; echo "[*] $(wc -l < /tmp/c09) candidates"
while read -r e; do [ "$(printf %s "$e" | md5sum | cut -d' ' -f1)" = "$h" ] && echo "$e"; done < /tmp/c09 | tee /tmp/o09
echo "[+] FLAG: FLAG{$(cat /tmp/o09)}"
```
<!-- END demo-kali s09 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s09 -->
```text
$ bash solves/s09_email_osint.sh
[*] hash 04a65f907f3b13f9e5c1a06aca388028
[*] 24 candidates
sophea.chan@lotus-trading.example
[+] FLAG: FLAG{sophea.chan@lotus-trading.example}
```
<!-- END demo-kali-output s09 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Hashing with a newline (`echo` adds one; use `printf %s`).
- Forgetting to lowercase.

### Advanced techniques and variations

- sha256 Gravatar hashes (newer accounts).
- Email headers and message IDs leak internal hostnames.

## Quick reference

| Clue / situation | First action |
|---|---|
| `gravatar.com/avatar/<hash>` | Hash candidate addresses and match |
