# Cloud logs (AWS CloudTrail)

> **Category:** Digital Forensics · Logs · **Difficulty:** Beginner → Intermediate · **Owner:** P1 · **Lab demo:** `solves/s20_cloud_logs.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Web server access logs](../web-server-logs/README.md) · [Log analysis (authentication logs)](../log-analysis/README.md)
> **Practice first:** exercise F20 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** CloudTrail records API calls in an AWS account as JSON: who (identity, access key), from where (IP, user agent), what (eventName, requestParameters) and whether it worked (errorCode).
- **Objective:** Isolate the malicious activity and read what was accessed or changed.
- **Concepts:** Identities and access keys, sourceIPAddress, userAgent, requestParameters, recon → collection → persistence patterns.
- **Typical difficulty:** Beginner → Intermediate.

## Recognition

- JSON with a top-level `Records` array; fields `eventName`, `eventSource`, `userIdentity`.
- Stories about leaked keys in repositories or CI.

## Prerequisites

- jq basics: `.Records[] | select(.sourceIPAddress == "…")`.
- Common recon calls: GetCallerIdentity, ListBuckets, ListUsers; defence evasion: StopLogging, DeleteTrail.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| jq | Filter and group JSON | `jq -r '.Records[] \| .eventName' ct.json \| sort \| uniq -c` |
| Athena / CloudTrail Lake | SQL over large trails (cloud) | `SELECT eventname, count(*) …` |
| Invictus / cloudtrail-parsers | Prepared queries for incident response | — |

### Scripts and automation

- `challenges/shared/scripts/flag_search.py <file or folder> -r` (flag in plain/encoded form anywhere)

## Solving workflow

1. Group by identity, IP and user agent to spot the odd one.
2. List that actor's calls in time order with errors.
3. Read requestParameters/responseElements of the interesting calls.
4. Map to tactics: recon, collection (GetObject), persistence (CreateAccessKey, UpdateFunctionConfiguration), evasion.

**If that fails:**
- Azure Activity/Sign-in logs, GCP Audit Logs: same questions, different field names.
- Data events (S3 object reads) only appear if enabled.

## Worked example (verified in the local lab)

`cloudtrail.json`: a day of API calls by the CI user; its key leaked and was used from an outside IP with Boto3.

Challenge files (`public/20/`): `README.txt`, `cloudtrail.json`

<!-- BEGIN demo-code s20 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s20_cloud_logs.py`_

```python
"""20 CloudTrail: group API calls by source IP and user agent, isolate the calls made with the leaked key from an
unusual IP, and read their requestParameters (CloudTrail records them, secrets included)."""
import collections
import json
from common import pub, step, show, done, find_flag

recs = json.loads(pub("20", "cloudtrail.json").read_text())["Records"]
show("records", len(recs))
show("(sourceIPAddress, userAgent) pairs", collections.Counter((r["sourceIPAddress"], r["userAgent"].split()[0]) for r in recs).most_common())
odd = [r for r in recs if not r["sourceIPAddress"].startswith("10.")]
step(f"Calls from outside the VPC ({odd[0]['sourceIPAddress']})")
flag = None
for r in odd:
    print(f"    {r['eventTime']}  {r['eventSource'].split('.')[0]:10} {r['eventName']:28} {r.get('errorCode', 'ok'):12} {json.dumps(r['requestParameters'])[:90]}")
    flag = flag or find_flag(json.dumps(r["requestParameters"]))
done(flag)
```
<!-- END demo-code s20 -->

Output of the verified run:

<!-- BEGIN demo-output s20 -->
```text
$ python3 solves/s20_cloud_logs.py
records: 46
    (sourceIPAddress, userAgent) pairs: [(('10.20.0.15', 'aws-cli/2.15.30'), 40), (('198.51.100.77', 'Boto3/1.34'), 5), (('198.51.100.77', 'python-requests/2.31'), 1)]
[*] Calls from outside the VPC (198.51.100.77)
    2026-03-14T01:29:45Z  sts        GetCallerIdentity            ok           null
    2026-03-14T01:31:26Z  iam        ListUsers                    AccessDenied null
    2026-03-14T01:33:02Z  s3         ListBuckets                  ok           null
    2026-03-14T01:34:24Z  s3         GetObject                    ok           {"bucketName": "corp-backups", "key": "db/2026-03-13.sql.gz"}
    2026-03-14T01:34:34Z  lambda     UpdateFunctionConfiguration  ok           {"functionName": "nightly-report", "environment": {"variables": {"REPORT_BUCKET": "corp-re
    2026-03-14T01:35:30Z  cloudtrail StopLogging                  AccessDenied {"name": "org-trail"}
[+] FLAG: FLAG{cloudtrail_records_request_parameters}
```
<!-- END demo-output s20 -->

**Why it works:** the outside IP's calls show recon, a backup download, then an `UpdateFunctionConfiguration` whose request parameters (recorded by CloudTrail) include an environment variable with the secret.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s20 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s20_cloud_logs.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 20 CloudTrail from a Kali terminal with jq: group by source IP + user agent, then list what the outside IP
# did, with request parameters.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=20; J=../public/$N/cloudtrail.json
jq -r '.Records[] | "\(.sourceIPAddress) \(.userAgent | split(" ")[0])"' $J | sort | uniq -c | sort -rn
ip=$(jq -r '.Records[].sourceIPAddress' $J | grep -v '^10\.' | sort -u | head -1); echo "[*] outside IP: $ip"
jq -r --arg ip "$ip" '.Records[] | select(.sourceIPAddress == $ip) | "\(.eventTime) \(.eventName) \(.errorCode // "ok") \(.requestParameters | tostring)"' $J | tee /tmp/f$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f$N | head -1)"
```
<!-- END demo-kali s20 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s20 -->
```text
$ bash solves/s20_cloud_logs.sh
40 10.20.0.15 aws-cli/2.15.30
      5 198.51.100.77 Boto3/1.34
      1 198.51.100.77 python-requests/2.31
[*] outside IP: 198.51.100.77
2026-03-14T01:29:45Z GetCallerIdentity ok null
2026-03-14T01:31:26Z ListUsers AccessDenied null
2026-03-14T01:33:02Z ListBuckets ok null
2026-03-14T01:34:24Z GetObject ok {"bucketName":"corp-backups","key":"db/2026-03-13.sql.gz"}
2026-03-14T01:34:34Z UpdateFunctionConfiguration ok {"functionName":"nightly-report","environment":{"variables":{"REPORT_BUCKET":"corp-reports","EXFIL_TOKEN":"FLAG{cloudtrail_records_request_parameters}"}}}
2026-03-14T01:35:30Z StopLogging AccessDenied {"name":"org-trail"}
[+] FLAG: FLAG{cloudtrail_records_request_parameters}
```
<!-- END demo-kali-output s20 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Filtering by user only (the same user also has legitimate traffic).
- Ignoring failed calls (AccessDenied shows what they tried).

### Advanced techniques and variations

- GuardDuty findings as a starting point.
- Session tokens (ASIA…) and role chains via AssumeRole.

## Quick reference

| Clue / situation | First action |
|---|---|
| Leaked key | Group by sourceIPAddress + userAgent |
| What changed | requestParameters of write calls |
