#!/usr/bin/env bash
# 10 IP -> ASN from a Kali terminal: an awk range lookup over the ip2asn table, then sort | uniq -c.
# (Live: `whois -h whois.cymru.com " -v 203.0.113.5"`, bgp.he.net, ipinfo.io; not run here.)
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/10
awk -F'\t' 'function n(ip, a) { split(ip, a, "."); return ((a[1] * 256 + a[2]) * 256 + a[3]) * 256 + a[4] }
  NR == FNR { lo[NR] = n($1); hi[NR] = n($2); as[NR] = $3; org[NR] = $5; k = NR; next }
  { x = n($1); for (i = 1; i <= k; i++) if (x >= lo[i] && x <= hi[i]) { print "AS" as[i], org[i]; break } }' $P/ip2asn-lab.tsv $P/attacker_ips.txt \
  | sort | uniq -c | sort -rn | tee /tmp/o10
org=$(head -1 /tmp/o10 | awk '{print $3}')
echo "[+] FLAG: FLAG{$(echo "$org" | tr 'A-Z-' 'a-z_')}"
