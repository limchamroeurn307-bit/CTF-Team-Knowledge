# Windows event logs

> **Category:** Digital Forensics · Windows artifacts · **Difficulty:** Beginner → Intermediate · **Owner:** P1 · **Lab demo:** `solves/s14_windows_event_logs.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Windows registry artifacts](../windows-registry/README.md) · [Log analysis (authentication logs)](../log-analysis/README.md)
> **Practice first:** exercise F14 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Windows logs security and system events with numeric IDs: logons (4624/4625), account changes (4720/4732), new services (7045), PowerShell script blocks (4104), log clearing (1102).
- **Objective:** Reconstruct the attack from the relevant event IDs and decode any embedded commands.
- **Concepts:** EVTX vs XML exports, event IDs, logon types, PowerShell `-enc` (base64 of UTF-16LE).
- **Typical difficulty:** Beginner → Intermediate.

## Recognition

- `.evtx` files (`ElfFile` magic) or XML/CSV exports.
- Questions: brute force, how they got in, what they created, which command ran.

## Prerequisites

- Logon type 2 = interactive, 3 = network, 10 = RDP.
- `powershell -enc X`: X = base64(UTF-16LE command).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| python-evtx / evtx_dump | Convert EVTX to XML (not run here) | `evtx_dump.py Security.evtx > sec.xml` |
| Chainsaw / Hayabusa | Fast hunting with Sigma rules over EVTX (not run here) | `chainsaw hunt logs/ -s sigma/` |
| xmllint / grep / jq | Query XML exports | `xmllint --xpath ...` |
| Event Viewer | Filter by ID on Windows | Filter Current Log → Event IDs |

### Scripts and automation

- `challenges/shared/scripts/flag_search.py <file or folder> -r` (flag in plain/encoded form anywhere)

## Solving workflow

1. Count events by ID to see what's there.
2. Failed logons by source (4625) → the successful one (4624) with the same IP/user.
3. What happened next: 4720/4732 (accounts), 7045 (services), 4688 (processes), 4104 (PowerShell).
4. Decode encoded commands; note 1102 (log cleared).

**If that fails:**
- No 4104 → look for 4688 with command lines, Sysmon (Event ID 1), or PowerShell console history files.
- Logs cleared → look at other channels or backups.

## Worked example (verified in the local lab)

`events.xml`: Security, System and PowerShell events exported with wevtutil from one workstation.

Challenge files (`public/14/`): `README.txt`, `events.xml`

<!-- BEGIN demo-code s14 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s14_windows_event_logs.py`_

```python
"""14 Windows event logs (wevtutil XML export): count events by ID, follow the brute force (4625 -> 4624),
the persistence (4720, 4732, 7045), then decode the PowerShell -enc command from Script Block Logging (4104)."""
import base64
import collections
import re
import xml.etree.ElementTree as ET
from common import pub, step, show, done, find_flag

NS = {"e": "http://schemas.microsoft.com/win/2004/08/events/event"}
evs = ET.parse(pub("14", "events.xml")).getroot().findall("e:Event", NS)
rows = []
for e in evs:
    sysn = e.find("e:System", NS)
    data = {d.get("Name"): d.text for d in e.findall("e:EventData/e:Data", NS)}
    rows.append((sysn.find("e:TimeCreated", NS).get("SystemTime")[:19], int(sysn.find("e:EventID", NS).text), data))
show("events by ID", dict(sorted(collections.Counter(r[1] for r in rows).items())))
fails = collections.Counter(r[2].get("IpAddress") for r in rows if r[1] == 4625)
show("4625 failed logons by source IP", dict(fails))
step("Timeline of the interesting IDs")
for t, eid, d in rows:
    if eid in (4624, 4720, 4732, 7045, 4104, 1102) and d.get("TargetUserName") != "j.doe":
        brief = {k: (v[:60] + "...") if v and len(v) > 60 else v for k, v in d.items()}
        print(f"    {t}  {eid}  {brief}")
block = next(d["ScriptBlockText"] for _, eid, d in rows if eid == 4104)
enc = re.search(r"-enc\s+(\S+)", block).group(1)
cmd = base64.b64decode(enc).decode("utf-16-le")
step("-enc = base64 of UTF-16LE text")
show("decoded command", cmd)
done(find_flag(cmd))
```
<!-- END demo-code s14 -->

Output of the verified run:

<!-- BEGIN demo-output s14 -->
```text
$ python3 solves/s14_windows_event_logs.py
events by ID: {1102: 1, 4104: 1, 4624: 26, 4625: 40, 4720: 1, 4732: 1, 7045: 1}
    4625 failed logons by source IP: {'198.51.100.23': 40}
[*] Timeline of the interesting IDs
    2026-03-14T02:01:29  4624  {'TargetUserName': 'Administrator', 'LogonType': '10', 'IpAddress': '198.51.100.23'}
    2026-03-14T02:02:24  4720  {'TargetUserName': 'svc_backup', 'SubjectUserName': 'Administrator'}
    2026-03-14T02:02:29  4732  {'MemberName': 'svc_backup', 'TargetUserName': 'Administrators'}
    2026-03-14T02:03:24  7045  {'ServiceName': 'WinUpdateHelper', 'ImagePath': 'C:\\Users\\Public\\svch0st.exe', 'StartType': 'auto start'}
    2026-03-14T02:04:24  4104  {'MessageNumber': '1', 'MessageTotal': '1', 'ScriptBlockText': 'powershell.exe -nop -w hidden -enc VwByAGkAdABlAC0ATwB1AHQAc...'}
    2026-03-14T02:05:24  1102  {'SubjectUserName': 'Administrator'}
[*] -enc = base64 of UTF-16LE text
    decoded command: Write-Output 'FLAG{scriptblock_logging_sees_all}' | Out-File C:\Users\Public\x.txt
[+] FLAG: FLAG{scriptblock_logging_sees_all}
```
<!-- END demo-output s14 -->

**Why it works:** 40 failed RDP logons from one IP end in a success; the attacker then creates an admin account, installs a service and runs an encoded PowerShell command, whose base64 decodes (as UTF-16LE) to the flag.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s14 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s14_windows_event_logs.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 14 Windows events from a Kali terminal: grep/sort/uniq count event IDs and IPs in the wevtutil XML, xmllint
# pulls the 4104 script block, base64 -d | iconv decodes PowerShell's -enc (UTF-16LE).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=14; X=../public/$N/events.xml
grep -oP '<EventID>\K\d+' $X | sort | uniq -c | sort -rn
grep '<EventID>4625<' $X | grep -oP 'IpAddress">\K[^<]+' | sort | uniq -c
for id in 4720 4732 7045 1102; do grep "<EventID>$id<" $X | grep -oP 'SystemTime="\K[^"]+|<Data Name="[^"]+">[^<]+' | tr '\n' ' '; echo; done
sb=$(xmllint --xpath "string(//*[local-name()='Event'][.//*[local-name()='EventID']='4104']//*[local-name()='Data'][@Name='ScriptBlockText'])" $X)
echo "[*] $sb" | cut -c1-90
echo "${sb##*-enc }" | base64 -d | iconv -f utf-16le -t utf-8 | tee /tmp/f$N; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f$N | head -1)"
```
<!-- END demo-kali s14 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s14 -->
```text
$ bash solves/s14_windows_event_logs.sh
40 4625
     26 4624
      1 7045
      1 4732
      1 4720
      1 4104
      1 1102
     40 198.51.100.23
2026-03-14T02:02:24.0000000Z <Data Name="TargetUserName">svc_backup <Data Name="SubjectUserName">Administrator 
2026-03-14T02:02:29.0000000Z <Data Name="MemberName">svc_backup <Data Name="TargetUserName">Administrators 
2026-03-14T02:03:24.0000000Z <Data Name="ServiceName">WinUpdateHelper <Data Name="ImagePath">C:\Users\Public\svch0st.exe <Data Name="StartType">auto start 
2026-03-14T02:05:24.0000000Z <Data Name="SubjectUserName">Administrator 
[*] powershell.exe -nop -w hidden -enc VwByAGkAdABlAC0ATwB1AHQAcAB1AHQAIAAnAEYATABBAEcAewB
Write-Output 'FLAG{scriptblock_logging_sees_all}' | Out-File C:\Users\Public\x.txt
[+] FLAG: FLAG{scriptblock_logging_sees_all}
```
<!-- END demo-kali-output s14 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Decoding `-enc` as UTF-8 (you get dotted garbage).
- Reading events in file order instead of time order.

### Advanced techniques and variations

- Sysmon logs (process trees, network, hashes).
- Lateral movement: 4648, 4769 (Kerberos), 5140 (shares).

## Quick reference

| Clue / situation | First action |
|---|---|
| 4625 ×N then 4624 | Brute force succeeded |
| `-enc` in 4104/4688 | base64 → UTF-16LE |
