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
