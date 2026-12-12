#!/usr/bin/env bash
# 12 Document metadata from a Kali terminal: exiftool on everything (pdfinfo for PDFs), grep for Windows paths.
# (metagoofil finds and downloads a domain's documents; not run here.)
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/12/downloads
exiftool -s -Title -Author -Creator -Producer -LastModifiedBy -Company * | grep -v '^$'
exiftool -s3 -Title -Author -LastModifiedBy * | grep -oP 'C:\\+Users\\+\K[^\\]+' | sort -u | tee /tmp/o12
echo "[+] FLAG: FLAG{$(head -1 /tmp/o12)}"
