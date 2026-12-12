# DNS exfiltration and covert channels

> **Category:** Digital Forensics · Network · **Difficulty:** Intermediate · **Owner:** P1 · **Lab demo:** `solves/s06_dns_exfil.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [PCAP analysis: HTTP traffic](../pcap-http-analysis/README.md)
> **Practice first:** exercise F06 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Data smuggled out inside DNS query names (or TXT answers) because DNS is rarely blocked.
- **Objective:** Find the channel, order the chunks, decode them.
- **Concepts:** Subdomain labels as data, encodings (hex, base32/base64), sequence numbers.
- **Typical difficulty:** Intermediate.

## Recognition

- Many queries to one unusual domain with long random-looking first labels.
- Labels of hex/base32 characters, often with a counter.
- TXT/NULL record types used by a workstation.

## Prerequisites

- Label limit 63 characters, name limit 253: data is split into chunks.
- DNS is case-insensitive: base32/hex are typical (base64 breaks).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Wireshark / tshark | Read and filter captures, follow streams, export objects | `tshark -r cap.pcap -Y http.request` |
| tshark fields | Dump only the query names | `tshark -r d.pcap -Y 'dns.flags.response==0' -T fields -e dns.qry.name` |
| CyberChef | Decode the joined chunks | *From Hex* / *From Base32* |

### Scripts and automation

- `challenges/digital-forensics/scripts/pcap_summary.py capture.pcap --export objs/` (protocols, conversations, HTTP, DNS oddities, credentials) (flags long/hex labels)
- shared `encoding_detector.py` for the joined data

## Solving workflow

1. List query names; group by parent domain.
2. Pick the domain with odd labels; extract the data labels and any sequence numbers.
3. Sort, de-duplicate (retransmissions), join, decode.
4. Check the result (file type, flag).

**If that fails:**
- Data in responses (TXT records) instead of queries.
- ICMP payloads, HTTP headers or TCP timing as other covert channels: same idea.

## Worked example (verified in the local lab)

`dns.pcap`: normal lookups plus TXT queries like `00-464c41477b646e73.x.badcdn.lab` from one host.

Challenge files (`public/06/`): `dns.pcap`

<!-- BEGIN demo-code s06 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s06_dns_exfil.py`_

```python
"""06 DNS exfiltration: data hidden in query names (hex chunks under one domain)."""
from collections import Counter
from common import pub, sh, step, show, done, find_flag

f = pub("06", "dns.pcap")
step("All query names; count by parent domain")
names = sh(f"tshark -r {f} -Y 'dns.flags.response == 0' -T fields -e dns.qry.name 2>/dev/null").split()
doms = Counter(".".join(n.split(".")[-3:]) for n in names)
show("queries per domain", dict(doms))
step("One domain has long random-looking labels: the exfiltration channel")
odd = [n for n in names if n.endswith("badcdn.lab")]
print("    " + "\n    ".join(odd[:4]) + "\n    ...")
step("Labels are 'NN-hexchunk': sort by NN, join the hex, decode")
chunks = sorted((n.split(".")[0].split("-") for n in odd), key=lambda x: int(x[0]))
data = bytes.fromhex("".join(c[1] for c in chunks))
show("decoded", data)
done(find_flag(data))
```
<!-- END demo-code s06 -->

Output of the verified run:

<!-- BEGIN demo-output s06 -->
```text
$ python3 solves/s06_dns_exfil.py
[*] All query names; count by parent domain
    queries per domain: {'updates.vendor.lab': 3, 'x.badcdn.lab': 4, 'mail.lab': 2}
[*] One domain has long random-looking labels: the exfiltration channel
    00-464c41477b646e73.x.badcdn.lab
    01-5f69735f6e6f745f.x.badcdn.lab
    02-6a7573745f666f72.x.badcdn.lab
    03-5f6e616d65737d.x.badcdn.lab
    ...
[*] Labels are 'NN-hexchunk': sort by NN, join the hex, decode
    decoded: b'FLAG{dns_is_not_just_for_names}'
[+] FLAG: FLAG{dns_is_not_just_for_names}
```
<!-- END demo-output s06 -->

**Why it works:** each label carries 8 bytes as hex with a sequence prefix; sorted and joined they decode to the flag.

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Missing the order (chunks arrive out of order).
- Including duplicate retransmissions.
- Decoding with the wrong case/alphabet.

### Advanced techniques and variations

- iodine/dnscat2 traffic (known tool formats).
- Encrypted payloads: look for the key elsewhere in the capture.

## Quick reference

| Clue / situation | First action |
|---|---|
| Long random subdomains | Dump qry.name → sort → decode |
| Hex-only labels | From Hex |
