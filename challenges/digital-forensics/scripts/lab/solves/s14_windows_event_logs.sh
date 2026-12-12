#!/usr/bin/env bash
# 14 Windows events from a Kali terminal: grep/sort/uniq count event IDs and IPs in the wevtutil XML, xmllint
# pulls the 4104 script block, base64 -d | iconv decodes PowerShell's -enc (UTF-16LE).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=14; X=../public/$N/events.xml
grep -oP '<EventID>\K\d+' $X | sort | uniq -c | sort -rn
grep '<EventID>4625<' $X | grep -oP 'IpAddress">\K[^<]+' | sort | uniq -c
for id in 4720 4732 7045 1102; do grep "<EventID>$id<" $X | grep -oP 'SystemTime="\K[^"]+|<Data Name="[^"]+">[^<]+' | tr '\n' ' '; echo; done
sb=$(xmllint --xpath "string(//*[local-name()='Event'][.//*[local-name()='EventID']='4104']//*[local-name()='Data'][@Name='ScriptBlockText'])" $X)
echo "[*] $sb" | cut -c1-90
echo "${sb##*-enc }" | base64 -d | iconv -f utf-16le -t utf-8 | tee /tmp/f$N; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f$N | head -1)"
