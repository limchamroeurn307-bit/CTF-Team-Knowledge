# Log analysis (authentication logs)

> **Category:** Digital Forensics · System artifacts · **Difficulty:** Beginner · **Owner:** P1 · **Lab demo:** `solves/s09_log_analysis.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Browser artifacts (SQLite history)](../browser-artifacts/README.md) · [Git history forensics](../git-history-forensics/README.md)
> **Practice first:** exercise F09 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** System and application logs record what happened: logins, commands, errors, web requests.
- **Objective:** Reconstruct the attack: who, from where, when, and what they did.
- **Concepts:** Log formats (syslog/auth.log, Apache/Nginx access logs, Windows EVTX), filtering and counting.
- **Typical difficulty:** Beginner.

## Recognition

- `auth.log`, `secure`, `access.log`, `*.evtx`, `journal` files.
- Questions: *attacker IP*, *compromised account*, *first command*, *time of*…

## Prerequisites

- sshd lines: `Failed password` vs `Accepted password|publickey`; sudo lines show the full command.
- Count, then filter, then read in time order.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| grep / awk / sort / uniq -c | Count and filter | `grep 'Failed password' auth.log \| awk '{print $(NF-3)}' \| sort \| uniq -c \| sort -rn` |
| jq | JSON logs | `jq -r 'select(.status==200) .path' log.json` |
| EvtxECmd / chainsaw / hayabusa | Windows event logs | `chainsaw hunt evtx/ -s sigma/` |

### Scripts and automation

- `challenges/shared/scripts/flag_search.py <file or folder> -r` (flag in plain/encoded form anywhere)
- shared `encoding_detector.py` for encoded command lines

## Solving workflow

1. Get an overview: event types and counts.
2. Find the anomaly (failed-login burst, odd user agent, 500 errors).
3. Pivot on the attacker's IP/user: first success, then everything after it.
4. Decode commands/payloads; build a timeline.

## Worked example (verified in the local lab)

`auth.log`: normal key logins, a burst of failed passwords from one IP, then a success and a sudo command.

Challenge files (`public/09/`): `auth.log`

<!-- BEGIN demo-code s09 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s09_log_analysis.py`_

```python
"""09 Log analysis: find the brute-force source, the account it broke into, and what it ran next."""
import base64
import re
from collections import Counter
from common import pub, step, show, done, find_flag

log = pub("09", "auth.log").read_text().splitlines()
step("Failed logins per source IP")
fails = Counter(re.search(r"from (\S+)", l).group(1) for l in log if "Failed password" in l)
show("top", fails.most_common(3))
attacker = fails.most_common(1)[0][0]
step(f"Successful logins from {attacker}")
ok = [l for l in log if "Accepted" in l and attacker in l]
print("    " + "\n    ".join(ok))
user = re.search(r"for (\S+) from", ok[0]).group(1)
step(f"Commands run by '{user}' afterwards (sudo lines)")
cmds = [l for l in log if "sudo:" in l and f" {user} :" in l]
print("    " + "\n    ".join(cmds))
b64 = re.search(r"echo (\S+) \| base64 -d", cmds[0]).group(1)
dec = base64.b64decode(b64).decode()
show("decoded command", dec)
done(find_flag(dec))
```
<!-- END demo-code s09 -->

Output of the verified run:

<!-- BEGIN demo-output s09 -->
```text
$ python3 solves/s09_log_analysis.py
[*] Failed logins per source IP
    top: [('203.0.113.77', 60)]
[*] Successful logins from 203.0.113.77
    Mar 14 09:30:54 web01 sshd[4242]: Accepted password for ubuntu from 203.0.113.77 port 51515 ssh2
[*] Commands run by 'ubuntu' afterwards (sudo lines)
    Mar 14 09:31:02 web01 sudo:   ubuntu : TTY=pts/1 ; PWD=/home/ubuntu ; USER=root ; COMMAND=/bin/bash -c echo ZWNobyBGTEFHe3RoZV9sb2dzX3Nhd190aGVfYXR0YWNrZXJ9ID4gL3RtcC8ueA== | base64 -d | sh
    decoded command: echo FLAG{the_logs_saw_the_attacker} > /tmp/.x
[+] FLAG: FLAG{the_logs_saw_the_attacker}
```
<!-- END demo-output s09 -->

**Why it works:** pivoting on the IP with most failures leads to the compromised account; its sudo line contains a base64 command that writes the flag.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s09 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s09_log_analysis.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 09 auth.log from a Kali terminal: count failures per IP, pivot on the top IP, read its sudo command, base64 -d.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
L=../public/09/auth.log
grep 'Failed password' $L | grep -oP 'from \K\S+' | sort | uniq -c | sort -rn | head -3
ip=$(grep 'Failed password' $L | grep -oP 'from \K\S+' | sort | uniq -c | sort -rn | awk 'NR==1{print $2}')
grep "Accepted" $L | grep "$ip"
user=$(grep "Accepted" $L | grep "$ip" | grep -oP 'for \K\S+' | head -1)
grep "sudo:.* $user :" $L
grep "sudo:.* $user :" $L | grep -oP 'echo \K\S+(?= \| base64 -d)' | base64 -d | tee /tmp/f09; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f09 | head -1)"
```
<!-- END demo-kali s09 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s09 -->
```text
$ bash solves/s09_log_analysis.sh
60 203.0.113.77
Mar 14 09:30:54 web01 sshd[4242]: Accepted password for ubuntu from 203.0.113.77 port 51515 ssh2
Mar 14 09:31:02 web01 sudo:   ubuntu : TTY=pts/1 ; PWD=/home/ubuntu ; USER=root ; COMMAND=/bin/bash -c echo ZWNobyBGTEFHe3RoZV9sb2dzX3Nhd190aGVfYXR0YWNrZXJ9ID4gL3RtcC8ueA== | base64 -d | sh
echo FLAG{the_logs_saw_the_attacker} > /tmp/.x
[+] FLAG: FLAG{the_logs_saw_the_attacker}
```
<!-- END demo-kali-output s09 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Reading the whole log top to bottom.
- Missing `invalid user` lines (different field positions).
- Time zones in log timestamps.

### Advanced techniques and variations

- Web logs: SQLi/LFI patterns, URL decoding, user agents of scanners.
- Correlating several logs by time.

## Quick reference

| Clue / situation | First action |
|---|---|
| Failed-login burst | Count by IP → pivot on the top one |
| Encoded command | base64 -d |
