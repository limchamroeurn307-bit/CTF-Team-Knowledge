# Web archives (Wayback Machine)

> **Category:** OSINT · History · **Difficulty:** Beginner · **Owner:** all · **Worked example:** illustrative, not executed (see note in that section)
> **Related:** [Domain, DNS and WHOIS reconnaissance](../domain-dns-whois/README.md) · [Username enumeration across platforms](../username-enumeration/README.md)

## Overview

- **What:** Archived copies of web pages show content that was changed or deleted: old team pages, removed posts, earlier versions of files.
- **Objective:** Find the right snapshot and the detail it contains.
- **Concepts:** Wayback snapshots, CDX API, archive.today, cached search results.
- **Typical difficulty:** Beginner.

## Recognition

- *The page was changed*, *the post was deleted*, *what did the site say in 2020?*.
- A URL that now returns 404.

## Prerequisites

- Snapshot URL form: `https://web.archive.org/web/<timestamp>/<url>`.
- The CDX API lists every capture of a URL or prefix.
- Only research what the challenge is about. Don't contact, follow or interact with real people; record sources as you go.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Wayback Machine | Snapshots by date | web.archive.org |
| CDX API | List captures, including files under a path | `http://web.archive.org/cdx/search/cdx?url=example.com/*&output=json&fl=timestamp,original&collapse=urlkey` |
| archive.today | Other archive with different coverage | archive.ph |
| waybackurls / gau | Collect archived URLs for a domain | `echo example.com \| waybackurls` |

### Scripts and automation

- `challenges/osint/scripts/evidence_logger.py add URL 'note' --file saved.png` (timestamped evidence log with hashes; `md` exports a table) (store the snapshot URL with its timestamp)

## Solving workflow

1. Look up the exact URL in the Wayback Machine; list captures with CDX.
2. Open captures around the relevant date; compare versions.
3. Search archived files (robots.txt, JS, PDFs) under the domain.
4. Record the snapshot URL (it includes the timestamp) as evidence.

## Worked example (illustrative, not executed)

**Not executed:** this method needs live internet services. Values shown are placeholders (reserved `example.*` names), not real results.

```bash
curl -s 'http://web.archive.org/cdx/search/cdx?url=ctf-target.example/team*&output=json&fl=timestamp,original'
# then open https://web.archive.org/web/<timestamp>/ctf-target.example/team.html
```
An older capture might still list a team member removed from today's page.

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Only checking the latest snapshot.
- Forgetting `www.` vs no `www.` and http vs https variants.

### Advanced techniques and variations

- Archived JS/CSS revealing old endpoints (pivot to web challenges).
- Google cache is gone; use other search engines' caches and archive.today.

## Quick reference

| Clue / situation | First action |
|---|---|
| Page changed/deleted | Wayback + CDX |
| Need all old URLs | waybackurls / gau |
