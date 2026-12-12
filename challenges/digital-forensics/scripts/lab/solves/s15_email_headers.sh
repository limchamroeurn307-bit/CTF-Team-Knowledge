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
