# IP addresses and ASN lookups

> **Category:** OSINT · Infrastructure · **Difficulty:** Beginner · **Owner:** all · **Lab demo:** `solves/s10_ip_asn.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Domain, DNS and WHOIS reconnaissance](../domain-dns-whois/README.md) · [Certificate transparency](../certificate-transparency/README.md)
> **Practice first:** exercise O10 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Every public IP belongs to a network announced by an Autonomous System (ASN) run by an organisation: an ISP, a cloud, a hosting company. Mapping IPs to ASNs groups attackers and identifies providers.
- **Objective:** Map addresses to ASN and organisation, group them, and pivot.
- **Concepts:** CIDR, RIR allocation (whois), BGP announcements, hosting vs residential ranges.
- **Typical difficulty:** Beginner.

## Recognition

- Lists of attacker IPs in logs; questions about provider, country or hosting company.

## Prerequisites

- `whois IP` shows the registered owner; BGP data shows who announces it now.
- Documentation ranges (192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24) never route on the internet.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| whois / Team Cymru | Owner and ASN | `whois -h whois.cymru.com " -v 203.0.113.5"` |
| bgp.he.net / ipinfo.io / RIPEstat | ASN, prefixes, peers (not run here) | web/API |
| iptoasn.com ip2asn tables | Offline bulk lookups | range table, as in the lab |
| Shodan / Censys | What runs on the IPs (not run here) | `shodan host IP` |

### Scripts and automation

- `challenges/osint/scripts/evidence_logger.py add URL 'note' --file saved.png` (timestamped evidence log with hashes; `md` exports a table)

## Solving workflow

1. Deduplicate addresses.
2. Look up ASN + organisation for each (bulk: Team Cymru, ip2asn table).
3. Group by ASN; note hosting vs residential.
4. Pivot: other prefixes of the same ASN, abuse contacts, passive DNS.

**If that fails:**
- IPv6: same idea, bigger prefixes.
- Anycast/CDN IPs (Cloudflare) hide the real origin: look for origin leaks in DNS history.

## Worked example (verified in the local lab)

22 attacker IPs and an offline ip2asn-style table (documentation ranges, private ASNs).

Challenge files (`public/10/`): `README.txt`, `attacker_ips.txt`, `ip2asn-lab.tsv`

<!-- BEGIN demo-code s10 -->
_File: `challenges/osint/scripts/lab/solves/s10_ip_asn.py`_

```python
"""10 IP and ASN lookups: map every address to the network that announces it (longest/containing range in an
ip2asn table; online: whois, bgp.he.net, ipinfo), then count by organisation."""
import collections
import ipaddress
from common import pub, step, show, done, find_flag

table = []
for line in pub("10", "ip2asn-lab.tsv").read_text().splitlines():
    a, b, asn, cc, org = line.split("\t")
    table.append((int(ipaddress.ip_address(a)), int(ipaddress.ip_address(b)), int(asn), org))
ips = pub("10", "attacker_ips.txt").read_text().split()
show("addresses", len(ips))
hits = collections.Counter()
for ip in ips:
    n = int(ipaddress.ip_address(ip))
    asn, org = next((asn, org) for a, b, asn, org in table if a <= n <= b)
    hits[(asn, org)] += 1
step("Addresses per announcing AS")
for (asn, org), k in hits.most_common():
    print(f"    AS{asn:<6} {org:24} {k}")
(asn, org), _ = hits.most_common(1)[0]
show("note", "the same AS announces ranges in two different /24 blocks: count by AS, not by prefix")
done(find_flag("FLAG{" + org.lower().replace("-", "_") + "}"))
```
<!-- END demo-code s10 -->

Output of the verified run:

<!-- BEGIN demo-output s10 -->
```text
$ python3 solves/s10_ip_asn.py
addresses: 22
[*] Addresses per announcing AS
    AS64502  NIGHTSKY-HOSTING         17
    AS64500  EXAMPLE-ACADEMIC-NET     3
    AS64503  METRO-FIBER-ISP          2
    note: the same AS announces ranges in two different /24 blocks: count by AS, not by prefix
[+] FLAG: FLAG{nightsky_hosting}
```
<!-- END demo-output s10 -->

**Why it works:** most addresses fall into two different ranges that the same AS announces, so counting by AS, not by /24, shows the hosting company.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s10 -->
_File: `challenges/osint/scripts/lab/solves/s10_ip_asn.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 10 IP -> ASN from a Kali terminal: an awk range lookup over the ip2asn table, then sort | uniq -c.
# (Live: `whois -h whois.cymru.com " -v 203.0.113.5"`, bgp.he.net, ipinfo.io; not run here.)
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/10
awk -F'\t' 'function n(ip, a) { split(ip, a, "."); return ((a[1] * 256 + a[2]) * 256 + a[3]) * 256 + a[4] }
  NR == FNR { lo[NR] = n($1); hi[NR] = n($2); as[NR] = $3; org[NR] = $5; k = NR; next }
  { x = n($1); for (i = 1; i <= k; i++) if (x >= lo[i] && x <= hi[i]) { print "AS" as[i], org[i]; break } }' $P/ip2asn-lab.tsv $P/attacker_ips.txt \
  | sort | uniq -c | sort -rn | tee /tmp/o10
org=$(head -1 /tmp/o10 | awk '{print $3}')
echo "[+] FLAG: FLAG{$(echo "$org" | tr 'A-Z-' 'a-z_')}"
```
<!-- END demo-kali s10 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s10 -->
```text
$ bash solves/s10_ip_asn.sh
17 AS64502 NIGHTSKY-HOSTING
      3 AS64500 EXAMPLE-ACADEMIC-NET
      2 AS64503 METRO-FIBER-ISP
[+] FLAG: FLAG{nightsky_hosting}
```
<!-- END demo-kali-output s10 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Grouping by /24 instead of by ASN.
- Trusting geolocation databases blindly (they disagree).

### Advanced techniques and variations

- Historical BGP (RIPE RIS) for who announced a prefix at incident time.
- Passive DNS for domains that pointed to the IPs.

## Quick reference

| Clue / situation | First action |
|---|---|
| List of IPs | ASN + org per IP, count by ASN |
