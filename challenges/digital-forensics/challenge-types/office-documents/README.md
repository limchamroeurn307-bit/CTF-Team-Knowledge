# Office documents (OOXML and macros)

> **Category:** Digital Forensics · Files · **Difficulty:** Beginner → Intermediate · **Owner:** P1 · **Lab demo:** `solves/s18_office_documents.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [PDF forensics](../pdf-forensics/README.md) · [Metadata analysis (EXIF and document properties)](../metadata-analysis/README.md) · [Embedded and appended files (carving)](../embedded-files/README.md)
> **Practice first:** exercise F18 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** `.docx/.xlsx/.pptx` are ZIP archives of XML parts. Data hides in very hidden sheets, white or tiny text, comments, custom properties, embedded objects; older `.doc/.xls` and `.docm/.xlsm` may carry VBA macros.
- **Objective:** List every part, find hidden content, extract macros safely.
- **Concepts:** OOXML parts, sheet states (hidden/veryHidden), sharedStrings, docProps, vbaProject.bin.
- **Typical difficulty:** Beginner → Intermediate.

## Recognition

- `file`: Microsoft OOXML / Zip archive; `[Content_Types].xml` inside.
- Macro hints: `.docm/.xlsm`, `vbaProject.bin`, 'enable content' lures.

## Prerequisites

- `veryHidden` sheets don't appear in Excel's Unhide dialog but are plain XML in the zip.
- Shared strings: cells of type `s` point into `xl/sharedStrings.xml`.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| unzip / zipinfo | List and read parts | `unzip -l x.xlsx; unzip -p x.xlsx xl/workbook.xml` |
| openpyxl / python-docx | Read workbooks/documents in Python | `load_workbook(x).worksheets` |
| olevba / oletools | Extract and analyse VBA macros (not run here) | `olevba x.docm` |
| exiftool | Document metadata | `exiftool x.xlsx` |

### Scripts and automation

- `challenges/shared/scripts/file_triage.py <file>` (real type by magic bytes, extension mismatch, next steps)
- `challenges/shared/scripts/flag_search.py <file or folder> -r` (flag in plain/encoded form anywhere)

## Solving workflow

1. List parts; read `docProps/core.xml` and `app.xml` (authors, times).
2. Workbooks: sheet states in `xl/workbook.xml`; read every sheet and sharedStrings.
3. Documents: `word/document.xml` (hidden text `<w:vanish/>`), comments, headers.
4. Macros: olevba; never enable them in Office.

**If that fails:**
- Old binary formats (`.doc/.xls`) → oletools (`olevba`, `oleid`), `xls2xlsx`.
- Password-protected → `office2john` + john.

## Worked example (verified in the local lab)

`quarterly.xlsx`: a visible Summary sheet with a white-on-white cell, and a `veryHidden` sheet named `cfg`.

Challenge files (`public/18/`): `quarterly.xlsx`

<!-- BEGIN demo-code s18 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s18_office_documents.py`_

```python
"""18 Office documents are ZIPs of XML. Look for veryHidden sheets (invisible even in Excel's Unhide dialog),
white-on-white cells and document properties."""
import base64
import re
import zipfile
from openpyxl import load_workbook
from common import pub, step, show, done, find_flag

x = pub("18", "quarterly.xlsx")
z = zipfile.ZipFile(x)
show("parts", z.namelist())
wbxml = z.read("xl/workbook.xml").decode()
show("sheets in workbook.xml", re.findall(r"<sheet [^>]*/>", wbxml))
core = z.read("docProps/core.xml").decode()
show("creator / lastModifiedBy / modified", re.findall(r"<(?:dc:creator|cp:lastModifiedBy|dcterms:modified)[^>]*>([^<]+)<", core))
wb = load_workbook(x)
step("Every sheet with its state; every cell of non-visible sheets")
flag = None
for ws in wb.worksheets:
    print(f"    {ws.title}: {ws.sheet_state}")
    if ws.sheet_state != "visible":
        for row in ws.iter_rows():
            for c in row:
                if c.value is not None:
                    print(f"      {c.coordinate} = {c.value}")
                    try:
                        flag = flag or find_flag(base64.b64decode(c.value).decode())
                    except Exception:
                        pass
white = \
        [c.coordinate for row in wb["Summary"].iter_rows() for c in row if c.value and c.font and c.font.color and c.font.color.rgb in ("FFFFFFFF", "00FFFFFF")]
show("white-font cells on Summary", white)
done(flag)
```
<!-- END demo-code s18 -->

Output of the verified run:

<!-- BEGIN demo-output s18 -->
```text
$ python3 solves/s18_office_documents.py
parts: ['docProps/app.xml', 'docProps/core.xml', 'xl/theme/theme1.xml', 'xl/worksheets/sheet1.xml', 'xl/worksheets/sheet2.xml', 'xl/styles.xml', '_rels/.rels', 'xl/workbook.xml', 'xl/_rels/workbook.xml.rels', '[Content_Types].xml']
    sheets in workbook.xml: ['<sheet xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" name="Summary" sheetId="1" state="visible" r:id="rId1"/>', '<sheet xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" name="cfg" sheetId="2" state="veryHidden" r:id="rId2"/>']
    creator / lastModifiedBy / modified: ['a.kowalski', '2026-12-12T16:36:37Z', 'x_operator']
[*] Every sheet with its state; every cell of non-visible sheets
    Summary: visible
    cfg: veryHidden
      A1 = export_token
      B1 = RkxBR3t2ZXJ5X2hpZGRlbl9pc19ub3RfaW52aXNpYmxlfQ==
    white-font cells on Summary: ['D10']
[+] FLAG: FLAG{very_hidden_is_not_invisible}
```
<!-- END demo-output s18 -->

**Why it works:** the hidden sheet is ordinary XML in the zip; its cell holds the token in base64.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s18 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s18_office_documents.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 18 Office file from a Kali terminal: it is a ZIP. unzip -l lists the parts, workbook.xml shows sheet states,
# the hidden sheet's XML holds the value (inline or via sharedStrings), base64 -d decodes it.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=18; X=../public/$N/quarterly.xlsx
unzip -l $X
unzip -p $X xl/workbook.xml | grep -oP '<sheet [^>]+/>'
unzip -p $X docProps/core.xml | grep -oP '<(dc:creator|cp:lastModifiedBy|dcterms:modified)[^>]*>[^<]+'
unzip -p $X xl/worksheets/sheet2.xml | grep -oP '<c r="[A-Z]+\d+"[^>]*>.*?</c>'
unzip -p $X xl/worksheets/sheet2.xml | grep -oP '<t>\K[A-Za-z0-9+/=]{16,}(?=</t>)' | base64 -d | tee /tmp/f$N; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f$N | head -1)"
```
<!-- END demo-kali s18 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s18 -->
```text
$ bash solves/s18_office_documents.sh
Archive:  ../public/18/quarterly.xlsx
  Length      Date    Time    Name
---------  ---------- -----   ----
      205  2026-03-14 02:17   docProps/app.xml
      606  2026-03-14 02:17   docProps/core.xml
    10140  2026-03-14 02:17   xl/theme/theme1.xml
      949  2026-03-14 02:17   xl/worksheets/sheet1.xml
      625  2026-03-14 02:17   xl/worksheets/sheet2.xml
     2680  2026-03-14 02:17   xl/styles.xml
      531  2026-03-14 02:17   _rels/.rels
      688  2026-03-14 02:17   xl/workbook.xml
      649  2026-03-14 02:17   xl/_rels/workbook.xml.rels
     1111  2026-03-14 02:17   [Content_Types].xml
---------                     -------
    18184                     10 files
<sheet xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" name="Summary" sheetId="1" state="visible" r:id="rId1"/>
<sheet xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" name="cfg" sheetId="2" state="veryHidden" r:id="rId2"/>
<dc:creator xmlns:dc="http://purl.org/dc/elements/1.1/">a.kowalski
<dcterms:modified xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:type="dcterms:W3CDTF">2026-12-12T16:36:37Z
<cp:lastModifiedBy>x_operator
<c r="A1" t="inlineStr"><is><t>export_token</t></is></c>
<c r="B1" t="inlineStr"><is><t>RkxBR3t2ZXJ5X2hpZGRlbl9pc19ub3RfaW52aXNpYmxlfQ==</t></is></c>
FLAG{very_hidden_is_not_invisible}
[+] FLAG: FLAG{very_hidden_is_not_invisible}
```
<!-- END demo-kali-output s18 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Opening the file in Excel and trusting what you see.
- Forgetting sharedStrings when grepping sheet XML.

### Advanced techniques and variations

- Excel 4.0 (XLM) macros in hidden macro sheets.
- Remote template injection (`settings.xml.rels` pointing to a URL).

## Quick reference

| Clue / situation | First action |
|---|---|
| `.xlsx` with few visible sheets | Check sheet `state` in workbook.xml |
| `vbaProject.bin` | olevba |
