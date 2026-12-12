"""10 IP and ASN lookups: map every address to the network that announces it (longest/containing range in an
ip2asn table; online: whois, bgp.he.net, ipinfo), then count by organisation."""
import collections
import ipaddress
from common import pub, step, show, done, find_flag

table = []
for line in pub("10", "ip2asn-lab.tsv").read_text().splitlines():
    a, b, asn, cc, org = line.split("\t")
    table.append((int(ipaddress.ip_address(a)), int(ipaddress.ip_address(b)), int(asn), org))
ips = pub("10", "attacker_ips.txt").read_text().split()
show("addresses", len(ips))
hits = collections.Counter()
for ip in ips:
    n = int(ipaddress.ip_address(ip))
    asn, org = next((asn, org) for a, b, asn, org in table if a <= n <= b)
    hits[(asn, org)] += 1
step("Addresses per announcing AS")
for (asn, org), k in hits.most_common():
    print(f"    AS{asn:<6} {org:24} {k}")
(asn, org), _ = hits.most_common(1)[0]
show("note", "the same AS announces ranges in two different /24 blocks: count by AS, not by prefix")
done(find_flag("FLAG{" + org.lower().replace("-", "_") + "}"))
