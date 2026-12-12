"""06 DNS exfiltration: data hidden in query names (hex chunks under one domain)."""
from collections import Counter
from common import pub, sh, step, show, done, find_flag

f = pub("06", "dns.pcap")
step("All query names; count by parent domain")
names = sh(f"tshark -r {f} -Y 'dns.flags.response == 0' -T fields -e dns.qry.name 2>/dev/null").split()
doms = Counter(".".join(n.split(".")[-3:]) for n in names)
show("queries per domain", dict(doms))
step("One domain has long random-looking labels: the exfiltration channel")
odd = [n for n in names if n.endswith("badcdn.lab")]
print("    " + "\n    ".join(odd[:4]) + "\n    ...")
step("Labels are 'NN-hexchunk': sort by NN, join the hex, decode")
chunks = sorted((n.split(".")[0].split("-") for n in odd), key=lambda x: int(x[0]))
data = bytes.fromhex("".join(c[1] for c in chunks))
show("decoded", data)
done(find_flag(data))
