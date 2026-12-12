"""14 Network configuration: Cisco 'password 7' is a reversible XOR with a public key string (the first two
digits are the starting offset). 'secret 5/8/9' are real hashes; only type 7 decodes."""
import re
from common import pub, step, show, done, find_flag

XLAT = b"dsfd;kfoA,.iyewrkldJKDHSUBsgvca69834ncxv9873254k;fg87"
cfg = pub("14", "running-config.txt").read_text()
for pat in [r"hostname .*", r"enable secret .*", r"username \S+ .*", r"snmp-server community .*", r"transport input .*", r"ip address .*"]:
    for m in re.findall(pat, cfg):
        print(f"    {m}")
step("Findings: telnet allowed, SNMP community 'publ1c', and a type 7 password")
enc = re.search(r"password 7 (\S+)", cfg).group(1)
seed, data = int(enc[:2]), bytes.fromhex(enc[2:])
pw = bytes(b ^ XLAT[(seed + i) % len(XLAT)] for i, b in enumerate(data)).decode()
show("type 7 decoded", pw)
done(find_flag(pw))
