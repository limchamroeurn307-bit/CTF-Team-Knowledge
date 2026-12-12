#!/usr/bin/env bash
# 06 DNS exfiltration from a Kali terminal: tshark query names -> count by domain -> sort chunks -> xxd -r -p.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/06/dns.pcap
tshark -r $P -Y 'dns.flags.response == 0' -T fields -e ip.src -e dns.qry.name 2>/dev/null > /tmp/f06.q
awk '{n=split($2,a,"."); print $1, a[n-2]"."a[n-1]"."a[n]}' /tmp/f06.q | sort | uniq -c | sort -rn
grep badcdn /tmp/f06.q | head -3
data=$(grep badcdn /tmp/f06.q | awk '{print $2}' | cut -d. -f1 | sort -t- -k1,1n -u | cut -d- -f2 | tr -d '\n')
echo "[*] joined hex: $data"
echo "$data" | xxd -r -p | tee /tmp/f06; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f06 | head -1)"
