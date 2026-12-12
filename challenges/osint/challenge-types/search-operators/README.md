# Search engine operators (dorking)

> **Category:** OSINT · Search · **Difficulty:** Beginner · **Owner:** all · **Worked example:** illustrative, not executed (see note in that section)
> **Related:** [Public records and document metadata](../public-documents/README.md) · [Organisation reconnaissance](../organisation-recon/README.md) · [Web archives (Wayback Machine)](../web-archives/README.md)

## Overview

- **What:** Search operators restrict results by site, file type, URL, title or date, turning a search engine into a precise research tool.
- **Objective:** Find specific pages, documents or mentions quickly and reproducibly.
- **Concepts:** `site:`, `filetype:`, `inurl:`, `intitle:`, quotes, `-exclude`, `before:/after:`; engine differences.
- **Typical difficulty:** Beginner.

## Recognition

- A target domain, name or phrase and a question that needs a specific document or page.

## Prerequisites

- Only research what the challenge is about. Don't contact, follow or interact with real people; record sources as you go.
- Operators differ by engine (Google, Bing, DuckDuckGo, Yandex); Yandex is strong for faces/places, Bing for some file types.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Google / Bing / DuckDuckGo / Yandex | Run the queries | e.g. `site:example.com filetype:pdf` |
| Google Hacking Database (exploit-db) | Ready-made dorks | search by category |
| Wayback Machine | When the result is gone | `web.archive.org/web/*/example.com/*` |

### Scripts and automation

- `challenges/osint/scripts/evidence_logger.py add URL 'note' --file saved.png` (timestamped evidence log with hashes; `md` exports a table)

## Solving workflow

1. Start broad with quotes around exact names.
2. Narrow: `site:`, `filetype:`, `inurl:`, date limits.
3. Try several engines; save result URLs and screenshots in the evidence log.
4. Open results passively (no logins, no forms).

**If that fails:**
- Engine shows nothing → archives, code search (GitHub), social platforms' own search.

## Worked example (illustrative, not executed)

**Not executed:** this method needs live internet services. Values shown are placeholders (reserved `example.*` names), not real results.

1. `"Lotus Trading" site:lotus-trading.example filetype:pdf` → list of public PDFs.
2. `site:lotus-trading.example inurl:careers` → hiring pages naming tools and teams.
3. `"@lotus-trading.example" -site:lotus-trading.example` → addresses mentioned elsewhere.
4. `site:pastebin.com "lotus-trading"` → leaks (record, don't use credentials).
5. Save every useful URL with `evidence_logger.py add`.

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Using operators the engine doesn't support (Google dropped `+`, `~`, `cache:`).
- Logging into found panels or using found credentials (out of scope, illegal).

### Advanced techniques and variations

- Combine with Certificate Transparency for subdomains, then dork each.
- Date-restricted searches for chronolocation.

## Quick reference

| Clue / situation | First action |
|---|---|
| Need a company's documents | `site:domain filetype:pdf` |
| Exact phrase | Quotes, then other engines |
