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
