# PDF forensics

> **Category:** Digital Forensics · Files · **Difficulty:** Beginner → Intermediate · **Owner:** P1 · **Lab demo:** `solves/s17_pdf_forensics.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Office documents (OOXML and macros)](../office-documents/README.md) · [Embedded and appended files (carving)](../embedded-files/README.md) · [Metadata analysis (EXIF and document properties)](../metadata-analysis/README.md)
> **Practice first:** exercise F17 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** A PDF is a set of numbered objects plus a cross-reference table. Edits are often appended (incremental updates), so old versions, removed text, attachments and scripts remain in the file.
- **Objective:** Find content that isn't visible: earlier revisions, compressed streams, embedded files, JavaScript, metadata.
- **Concepts:** Objects, streams (FlateDecode), xref/trailer, incremental updates (`%%EOF` count), /EmbeddedFiles, /JavaScript.
- **Typical difficulty:** Beginner → Intermediate.

## Recognition

- More than one `%%EOF`; `/Prev` in a trailer.
- Text 'redacted' with black boxes (content may still be there).
- `/JS`, `/OpenAction`, `/EmbeddedFile` in pdfid output.

## Prerequisites

- Streams are usually zlib-compressed (FlateDecode).
- Each revision ends with xref + trailer + `%%EOF`.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| pdfinfo / pdftotext / pdfdetach / pdfimages (poppler) | Metadata, text, attachments, images | `pdfdetach -saveall x.pdf` |
| qpdf | Decompress to readable QDF form | `qpdf --qdf --object-streams=disable x.pdf out.pdf` |
| pdfid / pdf-parser (Didier Stevens) | Triage risky keywords, dump objects (not run here) | `pdf-parser.py -s /JavaScript x.pdf` |
| peepdf | Interactive analysis of malicious PDFs | `peepdf -i x.pdf` |

### Scripts and automation

- `challenges/shared/scripts/flag_search.py <file or folder> -r` (flag in plain/encoded form anywhere)
- `challenges/digital-forensics/scripts/carve.py file -x out/` (signature scan + extraction, like binwalk -e)

## Solving workflow

1. `pdfinfo`, `pdftotext`, count `%%EOF`.
2. Decompress (`qpdf --qdf`) and read object by object.
3. Extract revisions by cutting at each `%%EOF`.
4. Check attachments, JavaScript, forms, metadata (XMP).

**If that fails:**
- Text drawn as vector shapes/images → `pdfimages`, render pages.
- Encrypted PDF → `qpdf --decrypt` (empty user password) or crack with john (`pdf2john`).

## Worked example (verified in the local lab)

`report.pdf`: the visible page says there are no internal references; the file has two revisions.

Challenge files (`public/17/`): `report.pdf`

<!-- BEGIN demo-code s17 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s17_pdf_forensics.py`_

```python
"""17 PDF forensics: two %%EOF markers mean an incremental update. Cut the file at the first %%EOF to get the
original revision, and decompress its content stream (FlateDecode)."""
import re
import zlib
from common import pub, sh, workdir, step, show, done, find_flag

pdf = pub("17", "report.pdf")
data = pdf.read_bytes()
show("pdfinfo", " | ".join(l for l in sh(f"pdfinfo {pdf}").splitlines() if l.split(":")[0] in ("Producer", "Title", "Author", "Pages")))
show("visible text", sh(f"pdftotext {pdf} -").strip())
eofs = [m.end() for m in re.finditer(rb"%%EOF\n?", data)]
show("%%EOF at", eofs)
show("startxref values", re.findall(rb"startxref\s+(\d+)", data))
d = workdir()
(d / "rev1.pdf").write_bytes(data[:eofs[0]])
step("Revision 1 (everything up to the first %%EOF) is a complete, older PDF")
old = sh(f"pdftotext {d}/rev1.pdf -").strip()
show("revision 1 text", old)
step("Same result by hand: inflate every FlateDecode stream")
for m in re.finditer(rb"stream\n(.*?)\nendstream", data, re.S):
    print("    " + zlib.decompress(m.group(1)).decode())
done(find_flag(old))
```
<!-- END demo-code s17 -->

Output of the verified run:

<!-- BEGIN demo-output s17 -->
```text
$ python3 solves/s17_pdf_forensics.py
pdfinfo: Pages:           1
    visible text: Q1 report. All figures final. No internal references.
    %%EOF at: [790, 1040]
    startxref values: [b'587', b'947']
[*] Revision 1 (everything up to the first %%EOF) is a complete, older PDF
    revision 1 text: Draft Q1 report. Internal reference: FLAG{incremental_updates_keep_history}
[*] Same result by hand: inflate every FlateDecode stream
    BT /F1 14 Tf 72 720 Td (Draft Q1 report. Internal reference: FLAG{incremental_updates_keep_history}) Tj ET
    BT /F1 14 Tf 72 720 Td (Q1 report. All figures final. No internal references.) Tj ET
[+] FLAG: FLAG{incremental_updates_keep_history}
```
<!-- END demo-output s17 -->

**Why it works:** the incremental update replaced the page's content object, but the original object (and a complete xref) still sit before the first `%%EOF`.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s17 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s17_pdf_forensics.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 17 PDF from a Kali terminal: pdfinfo + pdftotext for the visible document, grep -c %%EOF reveals revisions,
# head -c cuts revision 1, qpdf --qdf decompresses streams so the old text is readable in a text editor.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=17; P=../public/$N/report.pdf
pdfinfo $P | grep -E 'Producer|Title|Pages'
pdftotext $P -
echo "[*] %%EOF markers: $(grep -c '%%EOF' $P)"
end=$(grep -boa '%%EOF' $P | head -1 | cut -d: -f1); head -c $(( end + 6 )) $P > /tmp/rev1.pdf
pdftotext /tmp/rev1.pdf - | tee /tmp/f$N
qpdf --qdf --object-streams=disable $P /tmp/qdf$N.pdf; grep -a 'Tj' /tmp/qdf$N.pdf
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f$N | head -1)"
```
<!-- END demo-kali s17 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s17 -->
```text
$ bash solves/s17_pdf_forensics.sh
Pages:           1
Q1 report. All figures final. No internal references.

[*] %%EOF markers: 2
Draft Q1 report. Internal reference: FLAG{incremental_updates_keep_history}

BT /F1 14 Tf 72 720 Td (Q1 report. All figures final. No internal references.) Tj ET
[+] FLAG: FLAG{incremental_updates_keep_history}
```
<!-- END demo-kali-output s17 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Only running `strings` (compressed streams hide text).
- Trusting black-box redactions.

### Advanced techniques and variations

- Object streams (`/ObjStm`) hide objects inside compressed streams.
- Malicious PDFs: deobfuscate JavaScript with a JS sandbox.

## Quick reference

| Clue / situation | First action |
|---|---|
| Two `%%EOF` | Cut revision 1, read it |
| Nothing in strings | qpdf --qdf / inflate streams |
