# Email analysis (headers and attachments)

> **Category:** Digital Forensics · Files · **Difficulty:** Beginner · **Owner:** P1 · **Lab demo:** `solves/s15_email_headers.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [File signatures and repairing headers](../file-signatures/README.md) · [Embedded and appended files (carving)](../embedded-files/README.md)
> **Practice first:** exercise F15 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** An `.eml` file is text: headers (Received chain, From, Reply-To, authentication results) and MIME parts (bodies and base64 attachments).
- **Objective:** Find the real origin and the payload, without opening attachments on your machine.
- **Concepts:** Received headers (read bottom-up), SPF/DKIM/DMARC, MIME, base64/quoted-printable.
- **Typical difficulty:** Beginner.

## Recognition

- `.eml`/`.msg`/`.mbox` files; headers like `Received:`, `Content-Type: multipart/mixed`.
- Phishing stories: lookalike domains, urgent invoices.

## Prerequisites

- Each mail server adds a Received header at the top: the bottom one is the first hop.
- Headers can be folded over several lines (continuation lines start with whitespace).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Python `email` module | Parse headers and decode parts | `email.message_from_bytes(data, policy=email.policy.default)` |
| munpack / ripmime | Extract attachments | `munpack mail.eml` |
| MXToolbox header analyzer / mailheaders | Readable header view (online; don't paste sensitive mail) | paste headers |
| msgconvert / extract_msg | Outlook `.msg` → `.eml` | `extract_msg file.msg` |

### Scripts and automation

- `challenges/shared/scripts/file_triage.py <file>` (real type by magic bytes, extension mismatch, next steps)
- `challenges/shared/scripts/flag_search.py <file or folder> -r` (flag in plain/encoded form anywhere)

## Solving workflow

1. Read headers: Received bottom-up, From vs Reply-To vs Return-Path, Authentication-Results, Message-ID, X-Mailer.
2. List MIME parts; decode bodies (quoted-printable, base64).
3. Extract attachments to a sandbox folder; identify them by magic bytes.
4. Analyse attachments statically (zip listing, macros with olevba, PDFs).

**If that fails:**
- `.msg` (OLE) → convert first.
- Links instead of attachments → defang and analyse the URL, don't visit it.

## Worked example (verified in the local lab)

`suspicious.eml`: a 'Microsoft' invoice phish with three Received hops, SPF fail and a zip attachment.

Challenge files (`public/15/`): `suspicious.eml`

<!-- BEGIN demo-code s15 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s15_email_headers.py`_

```python
"""15 Email analysis: read the Received chain bottom-up (the first hop is the real origin), compare From,
Reply-To and Return-Path, check SPF/DKIM/DMARC, then extract the attachment safely (no opening)."""
import email
import email.policy
import io
import re
import zipfile
from common import pub, step, show, done, find_flag

msg = email.message_from_bytes(pub("15", "suspicious.eml").read_bytes(), policy=email.policy.default)
step("Received headers, oldest (bottom) first")
for i, h in enumerate(reversed(msg.get_all("Received")), 1):
    print(f"    hop {i}: {' '.join(str(h).split())}")
for k in ("From", "Reply-To", "Return-Path", "Authentication-Results", "X-Mailer", "Message-ID"):
    show(k, " ".join(str(msg[k]).split()))
show("origin IP of the first hop", re.search(r"\[(\d+\.\d+\.\d+\.\d+)\]", str(list(reversed(msg.get_all("Received")))[0])).group(1))
step("MIME parts")
flag = None
for part in msg.walk():
    print(f"    {part.get_content_type():30} {part.get_filename() or ''} {part.get('Content-Transfer-Encoding') or ''}")
    if part.get_filename():
        z = zipfile.ZipFile(io.BytesIO(part.get_payload(decode=True)))
        for n in z.namelist():
            content = z.read(n).decode()
            show(f"  {n} (read from the zip in memory)", content.strip())
            flag = find_flag(content)
done(flag)
```
<!-- END demo-code s15 -->

Output of the verified run:

<!-- BEGIN demo-output s15 -->
```text
$ python3 solves/s15_email_headers.py
[*] Received headers, oldest (bottom) first
    hop 1: from [192.168.56.10] (helo=attacker-pc) by mailer.micros0ft-security.example; Sat, 14 Mar 2026 07:11:58 +0000
    hop 2: from mailer.micros0ft-security.example (unknown [203.0.113.66]) by mx2.corp.lab with SMTP; Sat, 14 Mar 2026 07:12:01 +0000
    hop 3: from mx2.corp.lab (mx2.corp.lab [10.0.0.25]) by mail.corp.lab with ESMTPS; Sat, 14 Mar 2026 07:12:03 +0000
    From: Microsoft Account Team <security@micros0ft-security.example>
    Reply-To: billing-desk@freemail.example
    Return-Path: <bounce-7731@mailer.micros0ft-security.example>
    Authentication-Results: mx2.corp.lab; spf=fail (sender IP is 203.0.113.66) smtp.mailfrom=micros0ft-security.example; dkim=none; dmarc=fail
    X-Mailer: PHPMailer 6.1.4
    Message-ID: <20260314071158.7731@attacker-pc>
    origin IP of the first hop: 192.168.56.10
[*] MIME parts
    multipart/mixed                 
    text/plain                      quoted-printable
    application/zip                invoice_0314.zip base64
      invoice_0314.txt (read from the zip in memory): Payment reference: FLAG{headers_tell_the_real_story}
[+] FLAG: FLAG{headers_tell_the_real_story}
```
<!-- END demo-output s15 -->

**Why it works:** the first hop shows the sender's own machine and the mail server's IP; the attachment is base64 in the MIME body, and the zip holds the payload text.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s15 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s15_email_headers.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 15 Email from a Kali terminal: unfold headers, read Received bottom-up, compare From/Reply-To/Return-Path,
# cut the base64 attachment between its headers and the boundary, decode it and list/extract the zip.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=15; tr -d '\r' < ../public/$N/suspicious.eml > /tmp/e$N.eml; E=/tmp/e$N.eml     # SMTP files use CRLF line endings
sed -n '1,/^$/p' $E | sed -e ':a' -e 'N' -e '$!ba' -e 's/\n / /g' > /tmp/h$N
grep '^Received:' /tmp/h$N | tac | nl
grep -E '^(From|Reply-To|Return-Path|Authentication-Results|X-Mailer):' /tmp/h$N
grep -oP '^Content-(Type|Disposition): .*' $E
awk '/filename="invoice_0314.zip"/{f=1; next} f && /^$/ {if (s++) exit; next} f && s && !/^--/' $E | base64 -d > /tmp/inv$N.zip
unzip -l /tmp/inv$N.zip
unzip -p /tmp/inv$N.zip | tee /tmp/f$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f$N | head -1)"
```
<!-- END demo-kali s15 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s15 -->
```text
$ bash solves/s15_email_headers.sh
1	Received: from [192.168.56.10] (helo=attacker-pc) by mailer.micros0ft-security.example; Sat, 14 Mar 2026 07:11:58 +0000
     2	Received: from mailer.micros0ft-security.example (unknown [203.0.113.66]) by mx2.corp.lab with SMTP; Sat, 14 Mar 2026 07:12:01 +0000
     3	Received: from mx2.corp.lab (mx2.corp.lab [10.0.0.25]) by mail.corp.lab with ESMTPS; Sat, 14 Mar 2026 07:12:03 +0000
Return-Path: <bounce-7731@mailer.micros0ft-security.example>
Authentication-Results: mx2.corp.lab; spf=fail (sender IP is 203.0.113.66) smtp.mailfrom=micros0ft-security.example; dkim=none; dmarc=fail
From: "Microsoft Account Team" <security@micros0ft-security.example>
Reply-To: billing-desk@freemail.example
X-Mailer: PHPMailer 6.1.4
Content-Type: multipart/mixed; boundary="=_lab15_boundary_7731"
Content-Type: text/plain; charset="utf-8"
Content-Type: application/zip
Content-Disposition: attachment; filename="invoice_0314.zip"
Archive:  /tmp/inv15.zip
  Length      Date    Time    Name
---------  ---------- -----   ----
       53  2026-03-14 07:00   invoice_0314.txt
---------                     -------
       53                     1 file
Payment reference: FLAG{headers_tell_the_real_story}
[+] FLAG: FLAG{headers_tell_the_real_story}
```
<!-- END demo-kali-output s15 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Reading Received top-down.
- Missing CRLF line endings when using shell tools on SMTP files.

### Advanced techniques and variations

- DKIM signature verification (`dkimpy`).
- Tracking pixels and remote content in HTML parts.

## Quick reference

| Clue / situation | First action |
|---|---|
| Who really sent it | Bottom Received + Authentication-Results |
| Attachment | Decode base64 part, inspect without opening |
