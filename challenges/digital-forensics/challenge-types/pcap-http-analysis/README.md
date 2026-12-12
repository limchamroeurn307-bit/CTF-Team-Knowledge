# PCAP analysis: HTTP traffic

> **Category:** Digital Forensics · Network · **Difficulty:** Beginner → Intermediate · **Owner:** P1 · **Lab demo:** `solves/s05_pcap_http.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [DNS exfiltration and covert channels](../dns-exfiltration/README.md)
> **Practice first:** exercise F05 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** A packet capture of web traffic: the answer is in a request, a response body, a transferred file, or credentials.
- **Objective:** Reconstruct the conversations and extract the interesting object.
- **Concepts:** TCP reassembly, HTTP requests/responses, content encodings (gzip, chunked).
- **Typical difficulty:** Beginner to Intermediate.

## Recognition

- `.pcap`/`.pcapng` with HTTP (port 80/8080).
- Questions like *what did the attacker download*, *which file was exfiltrated*.

## Prerequisites

- Wireshark display filters: `http.request`, `http.response.code == 200`, `ip.addr == x`, `tcp.stream eq N`.
- Response bodies may be compressed (`Content-Encoding: gzip`) or the file itself compressed (`.gz`).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Wireshark / tshark | Read and filter captures, follow streams, export objects | `tshark -r cap.pcap -Y http.request` |
| Wireshark *Export Objects* | Save every HTTP-transferred file | File → Export Objects → HTTP |
| NetworkMiner | Files, credentials, hosts in one view | open the pcap |
| tcpflow | Write each TCP stream to a file | `tcpflow -r cap.pcap -o out/` |

### Scripts and automation

- `challenges/digital-forensics/scripts/pcap_summary.py capture.pcap --export objs/` (protocols, conversations, HTTP, DNS oddities, credentials)
- `challenges/shared/scripts/flag_search.py <file or folder> -r` (flag in plain/encoded form anywhere)

## Solving workflow

1. Overview: protocol hierarchy + conversations (`pcap_summary.py`).
2. List HTTP requests (who, host, URI, user agent).
3. Export objects; `file *` on the results; open the unusual one (decompress if needed).
4. Follow the TCP stream for anything not exported (POST bodies, odd ports).

**If that fails:**
- HTTPS: look for a key log file (`SSLKEYLOGFILE`) or private key in the challenge; otherwise only metadata (SNI, sizes) is available.
- Non-standard port: *Decode As → HTTP*.

## Worked example (verified in the local lab)

`traffic.pcap`: three HTTP downloads from an intranet server; one client with a different user agent fetches a `.gz` backup.

Challenge files (`public/05/`): `traffic.pcap`

<!-- BEGIN demo-code s05 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s05_pcap_http.py`_

```python
"""05 PCAP / HTTP: list the HTTP requests, export the transferred objects, open the interesting one."""
import gzip
from common import pub, workdir, sh, step, show, done, find_flag

f = pub("05", "traffic.pcap")
w = workdir()
step("Conversation overview: who talked to whom")
print("    " + sh(f"tshark -r {f} -q -z conv,tcp 2>/dev/null | sed -n '6,9p'").strip().replace("\n", "\n    "))
step("HTTP requests (host, URI, user agent)")
print("    " + sh(f"tshark -r {f} -Y http.request -T fields -e ip.src -e http.host -e http.request.uri -e http.user_agent 2>/dev/null").strip().replace("\n", "\n    "))
step("Export HTTP objects (Wireshark: File > Export Objects > HTTP)")
sh(f"tshark -r {f} --export-objects http,{w}/objects 2>/dev/null")
show("exported", sorted(p.name for p in (w / "objects").iterdir()))
gz = (w / "objects" / "secret.txt.gz").read_bytes()
show("file type", sh(f"file {w}/objects/secret.txt.gz").split(":", 1)[1])
txt = gzip.decompress(gz).decode()
show("decompressed (first lines)", "\n".join(txt.splitlines()[:2]))
done(find_flag(txt))
```
<!-- END demo-code s05 -->

Output of the verified run:

<!-- BEGIN demo-output s05 -->
```text
$ python3 solves/s05_pcap_http.py
[*] Conversation overview: who talked to whom
    10.0.0.66:40002            <-> 10.0.0.5:80                      4 1597 bytes       4 252 bytes       8 1849 bytes     0.700000000         0.3500
    10.0.0.23:40000            <-> 10.0.0.5:80                      3 260 bytes       4 220 bytes       7 480 bytes     0.000000000         0.3000
    10.0.0.23:40001            <-> 10.0.0.5:80                      3 243 bytes       4 235 bytes       7 478 bytes     0.350000000         0.3000
    ================================================================================
[*] HTTP requests (host, URI, user agent)
    10.0.0.23	intranet.lab	/	curl/8.5
    10.0.0.23	intranet.lab	/reports/q1.html	curl/8.5
    10.0.0.66	intranet.lab	/backup/secret.txt.gz	python-requests/2.32
[*] Export HTTP objects (Wireshark: File > Export Objects > HTTP)
    exported: ['%2f', 'q1.html', 'secret.txt.gz']
    file type: gzip compressed data, max compression, original size modulo 2^32 4598
    decompressed (first lines): CONFIDENTIAL backup
FLAG{http_objects_export_nicely}
[+] FLAG: FLAG{http_objects_export_nicely}
```
<!-- END demo-output s05 -->

**Why it works:** Export Objects reassembles the gzip file from its TCP segments; decompressing it reveals the flag. `strings` on the pcap finds nothing because the data is compressed.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s05 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s05_pcap_http.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 05 HTTP in a PCAP from a Kali terminal: tshark statistics, request list, --export-objects, zcat.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/05/traffic.pcap; W=$(mktemp -d)
capinfos -c $P 2>/dev/null | tail -1 || true
tshark -r $P -q -z http,tree 2>/dev/null | grep -E 'Total|GET' | head -4
tshark -r $P -Y http.request -T fields -e ip.src -e http.host -e http.request.uri -e http.user_agent 2>/dev/null
tshark -r $P --export-objects http,$W/obj >/dev/null 2>&1
ls $W/obj; file $W/obj/*
zcat $W/obj/secret.txt.gz | head -2 | tee /tmp/f05
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f05 | head -1)"
```
<!-- END demo-kali s05 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s05 -->
```text
$ bash solves/s05_pcap_http.sh
Number of packets:   22
Total HTTP Packets      6                                                       0.0075        100%          0.0200        0.150        
  GET                   3                                                       0.0037        100.00%       0.0100        0.150        
10.0.0.23	intranet.lab	/	curl/8.5
10.0.0.23	intranet.lab	/reports/q1.html	curl/8.5
10.0.0.66	intranet.lab	/backup/secret.txt.gz	python-requests/2.32
%2f
q1.html
secret.txt.gz
/tmp/tmp.3LQtQYyOQq/obj/%2f:           HTML document, ASCII text, with no line terminators
/tmp/tmp.3LQtQYyOQq/obj/q1.html:       HTML document, ASCII text, with no line terminators
/tmp/tmp.3LQtQYyOQq/obj/secret.txt.gz: gzip compressed data, max compression, original size modulo 2^32 4598
CONFIDENTIAL backup
FLAG{http_objects_export_nicely}
[+] FLAG: FLAG{http_objects_export_nicely}
```
<!-- END demo-kali-output s05 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Searching raw packets with `strings` (misses compressed or split data).
- Forgetting chunked/gzip decoding.
- Not checking odd user agents/hosts.

### Advanced techniques and variations

- USB HID captures (keystrokes), Bluetooth, Wi-Fi (WPA handshake cracking with aircrack-ng).
- Carving files from non-HTTP protocols (FTP data, SMB, TFTP).

## Quick reference

| Clue / situation | First action |
|---|---|
| HTTP in pcap | Export Objects → `file *` |
| Nothing in strings | Data is compressed/encoded |
