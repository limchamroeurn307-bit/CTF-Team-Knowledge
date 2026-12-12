# Certificate transparency

> **Category:** OSINT · Infrastructure · **Difficulty:** Beginner · **Owner:** all · **Worked example:** illustrative, not executed (see note in that section)
> **Related:** [Domain, DNS and WHOIS reconnaissance](../domain-dns-whois/README.md)

## Overview

- **What:** Every publicly trusted TLS certificate is logged; the logs list hostnames (subdomains) an organisation has used, including 'hidden' ones.
- **Objective:** Discover subdomains and their history from CT logs.
- **Concepts:** CT logs, SAN fields, wildcard certificates.
- **Typical difficulty:** Beginner.

## Recognition

- *Find the hidden subdomain*, *staging server*, *internal portal* questions.
- A domain with few public pages.

## Prerequisites

- crt.sh searches CT logs: `%.example.com` matches every subdomain.
- Wildcards (`*.example.com`) hide individual names.
- Only research what the challenge is about. Don't contact, follow or interact with real people; record sources as you go.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| crt.sh | Web/JSON search of CT logs | `https://crt.sh/?q=%25.example.com&output=json` |
| Censys / Shodan | Certificates seen on IPs | search by domain |
| subfinder / amass | Aggregate CT and other passive sources | `subfinder -d example.com` |

### Scripts and automation

- `challenges/osint/scripts/evidence_logger.py add URL 'note' --file saved.png` (timestamped evidence log with hashes; `md` exports a table)

## Solving workflow

1. Query crt.sh for `%.domain`.
2. Deduplicate names; sort by first-seen date.
3. Check which still resolve (`dig`), and what they serve (browser).
4. Record names and certificate IDs as evidence.

## Worked example (illustrative, not executed)

**Not executed:** this method needs live internet services. Values shown are placeholders (reserved `example.*` names), not real results.

```bash
curl -s 'https://crt.sh/?q=%25.ctf-target.example&output=json' | jq -r '.[].name_value' | sort -u
```
A name such as `staging-7f3a.ctf-target.example` that appears nowhere else is the lead to follow.

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Expecting internal-only names (private CAs are not logged).
- Ignoring expired certificates (old names are still useful).

### Advanced techniques and variations

- Organisation-name searches to find sibling domains.
- Certificate fingerprints to link servers.

## Quick reference

| Clue / situation | First action |
|---|---|
| Hidden subdomain | crt.sh `%.domain` |
| Wildcard only | Passive DNS / brute force wordlists |
