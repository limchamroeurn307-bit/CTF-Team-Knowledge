# Domain, DNS and WHOIS reconnaissance

> **Category:** OSINT · Infrastructure · **Difficulty:** Beginner · **Owner:** all · **Worked example:** illustrative, not executed (see note in that section)
> **Related:** [Certificate transparency](../certificate-transparency/README.md) · [Web archives (Wayback Machine)](../web-archives/README.md)

## Overview

- **What:** Domains reveal owners, hosting, subdomains, mail providers and history through DNS records and registration data.
- **Objective:** Collect the records the challenge asks about (TXT flags, mail servers, subdomains, registrant, IP history).
- **Concepts:** Record types (A, AAAA, MX, TXT, NS, CNAME, SOA), WHOIS/RDAP, passive DNS.
- **Typical difficulty:** Beginner.

## Recognition

- A domain name in the challenge; *TXT record*, *mail server*, *who registered*.
- Flags hidden in TXT records are a CTF classic.

## Prerequisites

- `dig` queries one record type at a time; `ANY` is often refused.
- WHOIS privacy hides most registrants now; history services may still have older data.
- Only research what the challenge is about. Don't contact, follow or interact with real people; record sources as you go.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| dig / nslookup | DNS records | `dig +short TXT example.com`; `dig MX example.com` |
| whois / RDAP | Registration data | `whois example.com` |
| SecurityTrails / DNSDumpster / ViewDNS | Passive DNS, historical records, subdomains | web |
| amass / subfinder | Subdomain enumeration (passive) | `subfinder -d example.com -silent` |

### Scripts and automation

- `challenges/osint/scripts/evidence_logger.py add URL 'note' --file saved.png` (timestamped evidence log with hashes; `md` exports a table)
- shared `encoding_detector.py` for encoded TXT values

## Solving workflow

1. Query A/AAAA/MX/NS/TXT/SOA/CAA with `dig`.
2. WHOIS/RDAP for registrar, dates, name servers.
3. Subdomains: certificate transparency + passive DNS.
4. Historical data if current records are clean; log each record with the date you saw it.

## Worked example (illustrative, not executed)

**Not executed:** this method needs live internet services. Values shown are placeholders (reserved `example.*` names), not real results.

```bash
dig +short TXT ctf-target.example          # e.g. "v=spf1 ..." and possibly an encoded string
dig +short MX ctf-target.example
whois ctf-target.example | grep -Ei 'registrar|creation|name server'
```
An encoded TXT value would then go through `encoding_detector.py`.

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Only checking the apex domain (subdomains carry the data).
- Querying ANY and assuming the empty reply means nothing exists.

### Advanced techniques and variations

- DNS zone transfer attempts (`dig AXFR @ns example.com`) only where authorised.
- Reverse IP lookups to find other sites on the same server.

## Quick reference

| Clue / situation | First action |
|---|---|
| Domain given | dig TXT/MX/NS + whois |
| Need subdomains | crt.sh + passive DNS |
