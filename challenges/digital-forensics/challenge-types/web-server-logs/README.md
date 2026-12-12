# Web server access logs

> **Category:** Digital Forensics · Logs · **Difficulty:** Beginner · **Owner:** P1 · **Lab demo:** `solves/s19_web_access_logs.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Log analysis (authentication logs)](../log-analysis/README.md) · [Cloud logs (AWS CloudTrail)](../cloud-logs/README.md) · [PCAP analysis: HTTP traffic](../pcap-http-analysis/README.md)
> **Practice first:** exercise F19 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Apache/Nginx access logs record every request: client IP, time, method, URL (with parameters), status, size, user agent. Attacks leave recognisable traces: scanners, injections, uploaded web shells and their commands.
- **Objective:** Find the attacker, the vulnerability used and what they did.
- **Concepts:** Combined log format, URL encoding, tool user agents (Nikto, sqlmap), web-shell patterns.
- **Typical difficulty:** Beginner.

## Recognition

- `access.log`, `access.log.1.gz`; lines like `IP - - [date] "GET /path HTTP/1.1" 200 1234 "ref" "UA"`.

## Prerequisites

- URL decoding (`%20` = space).
- Status codes: 200 OK, 30x redirect, 404 not found, 500 server error.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| awk / sort / uniq | Count IPs, paths, statuses | `awk '{print $1}' access.log \| sort \| uniq -c \| sort -rn` |
| grep / zgrep | Follow one IP or path | `grep '^1.2.3.4 ' access.log` |
| GoAccess / lnav | Interactive log viewers (not run here) | `goaccess access.log` |
| CyberChef | URL/base64 decoding | *URL Decode* |

### Scripts and automation

- `challenges/shared/scripts/flag_search.py <file or folder> -r` (flag in plain/encoded form anywhere)

## Solving workflow

1. Overview: top IPs, status codes, user agents.
2. Pick the suspicious client (errors, scanner UA) and list its requests in order.
3. Identify the phases: scanning, exploitation (SQLi/LFI/upload), post-exploitation (web shell parameters).
4. Decode parameters to get the commands.

**If that fails:**
- POST bodies aren't logged → combine with app logs or a PCAP.
- Attacker rotates IPs → pivot on user agent, timing or path.

## Worked example (verified in the local lab)

`access.log`: normal shop traffic plus one client running Nikto, then sqlmap, then using an uploaded PHP web shell.

Challenge files (`public/19/`): `access.log`

<!-- BEGIN demo-code s19 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s19_web_access_logs.py`_

```python
"""19 Web server access logs: find the noisy client, follow it from scanning (Nikto) to SQL injection (sqlmap)
to a web shell, and URL-decode the commands it ran."""
import base64
import collections
import re
from urllib.parse import unquote
from common import pub, step, show, done, find_flag

lines = pub("19", "access.log").read_text().splitlines()
rx = re.compile(r'(\S+) \S+ \S+ \[([^\]]+)\] "(\S+) (\S+) [^"]*" (\d{3}) (\d+) "[^"]*" "([^"]*)"')
recs = [rx.match(l).groups() for l in lines]
show("requests", len(recs))
show("top client IPs", collections.Counter(r[0] for r in recs).most_common(3))
ip = collections.Counter(r[0] for r in recs if r[4].startswith(("4", "5"))).most_common(1)[0][0]
step(f"Everything from {ip}")
for addr, ts, method, path, status, size, ua in recs:
    if addr == ip:
        print(f"    {ts[12:20]} {status} {method:4} {unquote(path)[:80]:80} {ua.split('/')[0][:12]}")
step("Commands sent to the web shell (?c=...)")
flag = None
for addr, ts, method, path, *_ in recs:
    if addr == ip and "?c=" in path:
        cmd = unquote(path.split("?c=")[1])
        m = re.search(r"echo (\S+) \| base64 -d", cmd)
        extra = f"  -> {base64.b64decode(m.group(1)).decode()}" if m else ""
        print(f"    {cmd}{extra}")
        flag = flag or (find_flag(base64.b64decode(m.group(1)).decode()) if m else None)
done(flag)
```
<!-- END demo-code s19 -->

Output of the verified run:

<!-- BEGIN demo-output s19 -->
```text
$ python3 solves/s19_web_access_logs.py
requests: 128
    top client IPs: [('203.0.113.99', 18), ('192.0.2.83', 4), ('192.0.2.60', 4)]
[*] Everything from 203.0.113.99
    08:18:54 404 GET  /admin                                                                           Mozilla
    08:18:56 404 GET  /.git/HEAD                                                                       Mozilla
    08:19:19 404 GET  /phpmyadmin/                                                                     Mozilla
    08:19:28 404 GET  /backup.zip                                                                      Mozilla
    08:19:56 404 GET  /wp-login.php                                                                    Mozilla
    08:20:06 404 GET  /server-status                                                                   Mozilla
    08:20:20 500 GET  /products?id=3'                                                                  sqlmap
    08:20:26 500 GET  /products?id=3 AND 1=1                                                           sqlmap
    08:20:49 500 GET  /products?id=3 AND 1=2                                                           sqlmap
    08:20:52 200 GET  /products?id=3 UNION ALL SELECT NULL,NULL,NULL-- -                               sqlmap
    08:21:13 200 GET  /products?id=3 UNION ALL SELECT username,password,NULL FROM users-- -            sqlmap
    08:21:26 302 POST /admin/login                                                                     Mozilla
    08:21:43 200 POST /admin/upload                                                                    Mozilla
    08:21:44 200 GET  /uploads/img_1337.php?c=id                                                       Mozilla
    08:22:03 200 GET  /uploads/img_1337.php?c=uname -a                                                 Mozilla
    08:22:24 200 GET  /uploads/img_1337.php?c=cat /etc/passwd                                          Mozilla
    08:22:39 200 GET  /uploads/img_1337.php?c=echo RkxBR3t3ZWJzaGVsbHNfbGVhdmVfYWNjZXNzX2xvZ3N9 | base Mozilla
    08:22:48 200 GET  /uploads/img_1337.php?c=rm -f /var/www/uploads/img_1337.php                      Mozilla
[*] Commands sent to the web shell (?c=...)
    id
    uname -a
    cat /etc/passwd
    echo RkxBR3t3ZWJzaGVsbHNfbGVhdmVfYWNjZXNzX2xvZ3N9 | base64 -d > /dev/shm/.note  -> FLAG{webshells_leave_access_logs}
    rm -f /var/www/uploads/img_1337.php
[+] FLAG: FLAG{webshells_leave_access_logs}
```
<!-- END demo-output s19 -->

**Why it works:** the web shell takes its command in `?c=`; URL-decoding the requests shows each command, one of which writes base64-encoded data.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s19 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s19_web_access_logs.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 19 Access log from a Kali terminal: awk counts IPs and error codes, grep follows one IP, python3's unquote
# URL-decodes the web-shell commands (or paste them into CyberChef).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=19; L=../public/$N/access.log
awk '{print $1}' $L | sort | uniq -c | sort -rn | head -3
ip=$(awk '$9 ~ /^[45]/ {print $1}' $L | sort | uniq -c | sort -rn | awk 'NR==1{print $2}'); echo "[*] most errors: $ip"
grep "^$ip " $L | awk -F'"' '{print $2 "  |  " $6}' | cut -c1-120
grep "^$ip " $L | grep -oP '\?c=\K[^ ]+' | python3 -c "import sys, urllib.parse; [print(urllib.parse.unquote(l.strip())) for l in sys.stdin]" | tee /tmp/c$N
grep -oP 'echo \K\S+(?= \| base64 -d)' /tmp/c$N | base64 -d | tee /tmp/f$N; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f$N | head -1)"
```
<!-- END demo-kali s19 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s19 -->
```text
$ bash solves/s19_web_access_logs.sh
18 203.0.113.99
      4 192.0.2.83
      4 192.0.2.64
[*] most errors: 203.0.113.99
GET /admin HTTP/1.1  |  Mozilla/5.00 (Nikto/2.5.0) (Evasions:None) (Test:000003)
GET /.git/HEAD HTTP/1.1  |  Mozilla/5.00 (Nikto/2.5.0) (Evasions:None) (Test:000003)
GET /phpmyadmin/ HTTP/1.1  |  Mozilla/5.00 (Nikto/2.5.0) (Evasions:None) (Test:000003)
GET /backup.zip HTTP/1.1  |  Mozilla/5.00 (Nikto/2.5.0) (Evasions:None) (Test:000003)
GET /wp-login.php HTTP/1.1  |  Mozilla/5.00 (Nikto/2.5.0) (Evasions:None) (Test:000003)
GET /server-status HTTP/1.1  |  Mozilla/5.00 (Nikto/2.5.0) (Evasions:None) (Test:000003)
GET /products?id=3%27 HTTP/1.1  |  sqlmap/1.8.4#stable (https://sqlmap.org)
GET /products?id=3%20AND%201%3D1 HTTP/1.1  |  sqlmap/1.8.4#stable (https://sqlmap.org)
GET /products?id=3%20AND%201%3D2 HTTP/1.1  |  sqlmap/1.8.4#stable (https://sqlmap.org)
GET /products?id=3%20UNION%20ALL%20SELECT%20NULL%2CNULL%2CNULL--%20- HTTP/1.1  |  sqlmap/1.8.4#stable (https://sqlmap.or
GET /products?id=3%20UNION%20ALL%20SELECT%20username%2Cpassword%2CNULL%20FROM%20users--%20- HTTP/1.1  |  sqlmap/1.8.4#st
POST /admin/login HTTP/1.1  |  Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36
POST /admin/upload HTTP/1.1  |  Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36
GET /uploads/img_1337.php?c=id HTTP/1.1  |  Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126.0 Sa
GET /uploads/img_1337.php?c=uname%20-a HTTP/1.1  |  Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/
GET /uploads/img_1337.php?c=cat%20/etc/passwd HTTP/1.1  |  Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 
GET /uploads/img_1337.php?c=echo%20RkxBR3t3ZWJzaGVsbHNfbGVhdmVfYWNjZXNzX2xvZ3N9%20%7C%20base64%20-d%20%3E%20/dev/shm/.no
GET /uploads/img_1337.php?c=rm%20-f%20/var/www/uploads/img_1337.php HTTP/1.1  |  Mozilla/5.0 (Windows NT 10.0; Win64; x6
id
uname -a
cat /etc/passwd
echo RkxBR3t3ZWJzaGVsbHNfbGVhdmVfYWNjZXNzX2xvZ3N9 | base64 -d > /dev/shm/.note
rm -f /var/www/uploads/img_1337.php
FLAG{webshells_leave_access_logs}
[+] FLAG: FLAG{webshells_leave_access_logs}
```
<!-- END demo-kali-output s19 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Reading only 4xx/5xx (successful attacks return 200).
- Forgetting rotated/compressed logs.

### Advanced techniques and variations

- Correlate log time with filesystem timelines.
- Detect time-based blind SQLi by response times (if logged, `%D`/`$request_time`).

## Quick reference

| Clue / situation | First action |
|---|---|
| Nikto/sqlmap user agents | Follow that IP |
| `/uploads/*.php?cmd=` | Web shell: decode the commands |
