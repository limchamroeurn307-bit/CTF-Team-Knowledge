# Organisation reconnaissance

> **Category:** OSINT · Organisations · **Difficulty:** Beginner · **Owner:** all · **Lab demo:** `solves/s13_organisation_recon.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Email address OSINT](../email-osint/README.md) · [Public records and document metadata](../public-documents/README.md) · [Search engine operators (dorking)](../search-operators/README.md)
> **Practice first:** exercise O13 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Mapping an organisation: people and roles, email format, offices, technologies, domains. The output feeds social engineering assessments and attack surface reviews (in authorised scopes).
- **Objective:** Build a people/roles list and derive contact details for a target role.
- **Concepts:** Team pages, job ads (technologies), email patterns, subsidiaries and domains.
- **Typical difficulty:** Beginner.

## Recognition

- A company name or domain and a role-based question (the CFO, the IT admin).

## Prerequisites

- Only research what the challenge is about. Don't contact, follow or interact with real people; record sources as you go.
- One confirmed personal address reveals the format for everyone.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Company website / LinkedIn | People and roles | team, about, careers pages |
| theHarvester / hunter.io | Addresses and subdomains from public sources (not run here) | `theHarvester -d example.com -b all` |
| grep / curl -s | Pull names and addresses from saved pages | `grep -oP '[\w.]+@example\.com' *.html` |
| Crunchbase / registries | Officers, subsidiaries (not run here) | web |

### Scripts and automation

- `challenges/osint/scripts/username_variants.py "First Last" --urls` (handle candidates + profile URLs; makes no requests)
- `challenges/osint/scripts/evidence_logger.py add URL 'note' --file saved.png` (timestamped evidence log with hashes; `md` exports a table)

## Solving workflow

1. Save the website (team, contact, careers, press).
2. List people and roles; list published addresses.
3. Infer the address format; build the target's address.
4. Verify passively (the address appears elsewhere, mail server accepts the format only if in scope).

**If that fails:**
- No team page → LinkedIn, conference talks, press releases.
- Several formats → look for the most recent examples.

## Worked example (verified in the local lab)

`site/`: an offline copy of a company website with team, contact and careers pages.

Challenge files (`public/13/`): `README.txt`, `site`

<!-- BEGIN demo-code s13 -->
_File: `challenges/osint/scripts/lab/solves/s13_organisation_recon.py`_

```python
"""13 Organisation recon: collect names and roles from the website, learn the email format from any published
address, then build the target's address."""
import re
from common import pub, step, show, done, find_flag

site = pub("13", "site")
team = re.findall(r"<h3>([^<]+)</h3><p class=\"role\">([^<]+)</p>", (site / "team.html").read_text())
show("team", team)
emails = sorted({e for f in site.glob("*.html") for e in re.findall(r"[\w.+-]+@[\w.-]+\.example", f.read_text())})
show("published addresses", emails)
step("Pattern: compare each personal address with the names on the team page")
for e in emails:
    local = e.split("@")[0]
    for n, _ in team:
        f, l = n.lower().split()
        if local == f"{f}.{l}":
            print(f"    {e} = first.last ({n})")
cfo = next(n for n, r in team if "Financial" in r)
f, l = cfo.lower().split()
addr = f"{f}.{l}@lotus-trading.example"
show("CFO", f"{cfo} -> {addr}")
done(find_flag("FLAG{" + addr + "}"))
```
<!-- END demo-code s13 -->

Output of the verified run:

<!-- BEGIN demo-output s13 -->
```text
$ python3 solves/s13_organisation_recon.py
team: [('Lina Sok', 'Head of Communications'), ('Vuthy Chea', 'Chief Financial Officer'), ('Sophea Chan', 'IT Administrator'), ('Ratana Lim', 'Sales Manager'), ('Dara Ouk', 'Chief Executive Officer')]
    published addresses: ['info@lotus-trading.example', 'lina.sok@lotus-trading.example', 'ratana.lim@lotus-trading.example']
[*] Pattern: compare each personal address with the names on the team page
    lina.sok@lotus-trading.example = first.last (Lina Sok)
    ratana.lim@lotus-trading.example = first.last (Ratana Lim)
    CFO: Vuthy Chea -> vuthy.chea@lotus-trading.example
[+] FLAG: FLAG{vuthy.chea@lotus-trading.example}
```
<!-- END demo-output s13 -->

**Why it works:** two published addresses use `first.last`, so the CFO's address follows the same pattern.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s13 -->
_File: `challenges/osint/scripts/lab/solves/s13_organisation_recon.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 13 Organisation recon from a Kali terminal: grep names/roles and emails out of the site copy, derive the format.
# (Live: theHarvester, hunter.io, LinkedIn searches; not run here.)
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
S=../public/13/site
paste -d'|' <(grep -oP '<h3>\K[^<]+' $S/team.html) <(grep -oP 'class="role">\K[^<]+' $S/team.html)
grep -ohP '[\w.+-]+@lotus-trading\.example' $S/*.html | sort -u
cfo=$(paste -d'|' <(grep -oP '<h3>\K[^<]+' $S/team.html) <(grep -oP 'class="role">\K[^<]+' $S/team.html) | grep Financial | cut -d'|' -f1)
addr="$(echo "$cfo" | tr 'A-Z ' 'a-z.')@lotus-trading.example"; echo "[*] CFO $cfo -> $addr (format first.last)"
echo "[+] FLAG: FLAG{$addr}"
```
<!-- END demo-kali s13 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s13 -->
```text
$ bash solves/s13_organisation_recon.sh
Lina Sok|Head of Communications
Vuthy Chea|Chief Financial Officer
Sophea Chan|IT Administrator
Ratana Lim|Sales Manager
Dara Ouk|Chief Executive Officer
info@lotus-trading.example
lina.sok@lotus-trading.example
ratana.lim@lotus-trading.example
[*] CFO Vuthy Chea -> vuthy.chea@lotus-trading.example (format first.last)
[+] FLAG: FLAG{vuthy.chea@lotus-trading.example}
```
<!-- END demo-kali-output s13 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Guessing a format from one generic address (`info@`).
- Contacting employees to 'check' an address.

### Advanced techniques and variations

- Technology fingerprinting from job ads and DNS (MX/TXT records).
- Subsidiaries and acquired domains.

## Quick reference

| Clue / situation | First action |
|---|---|
| Need someone's address | Find one real address → apply its format |
