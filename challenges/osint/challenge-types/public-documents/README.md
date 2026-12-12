# Public records and document metadata

> **Category:** OSINT · Documents · **Difficulty:** Beginner · **Owner:** all · **Lab demo:** `solves/s12_document_metadata.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Organisation reconnaissance](../organisation-recon/README.md) · [Search engine operators (dorking)](../search-operators/README.md) · [Email address OSINT](../email-osint/README.md)
> **Practice first:** exercise O12 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Documents published by an organisation (PDF, Office) carry metadata: authors, usernames in file paths, software versions, creation dates. Public records (company registries, court filings) add names and addresses.
- **Objective:** Harvest the documents, dump their metadata and extract people, usernames and systems.
- **Concepts:** PDF Info dictionary/XMP, Office docProps, file paths in titles, registry records.
- **Typical difficulty:** Beginner.

## Recognition

- A target organisation with downloadable reports, price lists, forms.
- Questions about internal usernames, software, employees.

## Prerequisites

- Only research what the challenge is about. Don't contact, follow or interact with real people; record sources as you go.
- PDF converters often put the source file's full path in Title.
- Office: core.xml (creator, lastModifiedBy), app.xml (company, template).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| exiftool | Metadata of every file type | `exiftool -s -Title -Author -Creator *` |
| pdfinfo | PDF Info dictionary | `pdfinfo x.pdf` |
| metagoofil / FOCA | Find + download a domain's documents and extract metadata (not run here) | `metagoofil -d example.com -t pdf,docx` |
| OpenCorporates / national registries | Company officers and filings (not run here) | web |

### Scripts and automation

- `challenges/osint/scripts/evidence_logger.py add URL 'note' --file saved.png` (timestamped evidence log with hashes; `md` exports a table)

## Solving workflow

1. Collect documents (site search, `site:` dorks, archives).
2. Dump metadata for all files at once.
3. Extract usernames, names, software versions and dates; dedupe.
4. Cross-check names with registries and the website.

**If that fails:**
- Metadata stripped → document content (footers, signatures), images inside documents (EXIF).
- Old versions in web archives may still have metadata.

## Worked example (verified in the local lab)

`downloads/`: three PDFs and a DOCX saved from the company's website.

Challenge files (`public/12/`): `README.txt`, `downloads`

<!-- BEGIN demo-code s12 -->
_File: `challenges/osint/scripts/lab/solves/s12_document_metadata.py`_

```python
"""12 Public documents: published PDFs and Office files carry metadata (author, software, original file path)
that leaks usernames, internal paths and software versions. Dump it for every file."""
import re
import zipfile
from common import pub, step, show, done, find_flag
import subprocess

docs = sorted(pub("12", "downloads").iterdir())
step("pdfinfo / docProps for every document")
user = None
for d in docs:
    if d.suffix == ".pdf":
        info = subprocess.run(["pdfinfo", str(d)], capture_output=True, text=True).stdout
        meta = {k.strip(): v.strip() for k, v in (l.split(":", 1) for l in info.splitlines() if ":" in l) if k.strip() in ("Title", "Author", "Creator", "Producer")}
    else:
        core = zipfile.ZipFile(d).read("docProps/core.xml").decode()
        meta = dict(re.findall(r"<(?:dc|cp):(creator|lastModifiedBy|title)>([^<]*)<", core))
    print(f"    {d.name}: {meta}")
    for v in meta.values():
        m = re.search(r"C:\\+Users\\+([^\\]+)\\", v)
        user = user or (m and m.group(1))
show("username in a Windows path", user)
done(find_flag("FLAG{" + user + "}"))
```
<!-- END demo-code s12 -->

Output of the verified run:

<!-- BEGIN demo-output s12 -->
```text
$ python3 solves/s12_document_metadata.py
[*] pdfinfo / docProps for every document
    annual_report_2025.pdf: {'Title': 'Annual report 2025', 'Author': 'Lotus Trading', 'Creator': 'Microsoft Word', 'Producer': 'macOS Quartz PDFContext'}
    holidays_2026.docx: {'title': 'Holiday schedule', 'creator': 'HR', 'lastModifiedBy': 'Lina Sok'}
    price_list_q1.pdf: {'Title': 'Price list Q1', 'Author': 'Ratana Lim', 'Creator': 'Writer', 'Producer': 'LibreOffice 7.6'}
    supplier_terms.pdf: {'Title': 'C:\\Users\\vchea_fin\\Documents\\finance\\supplier_terms_v3.docx', 'Author': 'Finance', 'Creator': 'Microsoft Word for Microsoft 365', 'Producer': 'Microsoft Word for Microsoft 365'}
    username in a Windows path: vchea_fin
[+] FLAG: FLAG{vchea_fin}
```
<!-- END demo-output s12 -->

**Why it works:** one PDF's Title is the full path of the Word file it was exported from, including the author's Windows username.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s12 -->
_File: `challenges/osint/scripts/lab/solves/s12_document_metadata.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 12 Document metadata from a Kali terminal: exiftool on everything (pdfinfo for PDFs), grep for Windows paths.
# (metagoofil finds and downloads a domain's documents; not run here.)
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/12/downloads
exiftool -s -Title -Author -Creator -Producer -LastModifiedBy -Company * | grep -v '^$'
exiftool -s3 -Title -Author -LastModifiedBy * | grep -oP 'C:\\+Users\\+\K[^\\]+' | sort -u | tee /tmp/o12
echo "[+] FLAG: FLAG{$(head -1 /tmp/o12)}"
```
<!-- END demo-kali s12 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s12 -->
```text
$ bash solves/s12_document_metadata.sh
======== annual_report_2025.pdf
Title                           : Annual report 2025
Author                          : Lotus Trading
Creator                         : Microsoft Word
Producer                        : macOS Quartz PDFContext
======== holidays_2026.docx
Title                           : Holiday schedule
Creator                         : HR
LastModifiedBy                  : Lina Sok
Company                         : 
======== price_list_q1.pdf
Title                           : Price list Q1
Author                          : Ratana Lim
Creator                         : Writer
Producer                        : LibreOffice 7.6
======== supplier_terms.pdf
Title                           : C:\Users\vchea_fin\Documents\finance\supplier_terms_v3.docx
Author                          : Finance
Creator                         : Microsoft Word for Microsoft 365
Producer                        : Microsoft Word for Microsoft 365
    4 image files read
vchea_fin
[+] FLAG: FLAG{vchea_fin}
```
<!-- END demo-kali-output s12 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Checking only Author (Title and Producer/Creator leak too).
- Not recording where each document came from.

### Advanced techniques and variations

- XMP history (`xmpMM:History`) shows editing software and dates.
- Printer/scanner metadata in scanned PDFs.

## Quick reference

| Clue / situation | First action |
|---|---|
| Company documents | exiftool on all of them |
| `C:\Users\name\` in metadata | Internal username |
