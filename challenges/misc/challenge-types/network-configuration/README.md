# Network device configuration analysis

> **Category:** Misc · Networks · **Difficulty:** Beginner · **Owner:** all · **Lab demo:** `solves/s14_network_config.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Encoding chains (data transformation)](../encoding-chains/README.md)
> **Practice first:** exercise M14 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Router/switch/firewall configs leak credentials and weaknesses: reversible Cisco type 7 passwords, default SNMP communities, telnet, weak ACLs, subnet details.
- **Objective:** Read the config, decode reversible secrets and list the security problems.
- **Concepts:** Cisco IOS password types (7 reversible, 5/8/9 hashes), interfaces/subnets, management access.
- **Typical difficulty:** Beginner.

## Recognition

- `show running-config` output: `hostname`, `interface`, `username … password 7 …`.
- Firewall exports (iptables-save, pfSense XML, FortiGate configs).

## Prerequisites

- Type 7 = XOR with a public 53-byte key, starting at the offset in the first two digits.
- Type 5 = MD5-crypt (crack with hashcat -m 500); 8/9 = PBKDF2/scrypt (slow).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| ciscot7 / online type 7 decoders | Decode type 7 | `python3 ciscot7.py -d -p 0822…` |
| hashcat | Crack type 5/8/9 | `hashcat -m 500 hash wordlist` |
| ipcalc / sipcalc | Subnet questions | `ipcalc 10.10.20.1/24` |
| grep | Pull the security-relevant lines | `grep -E 'password\|secret\|community\|transport'` |

### Scripts and automation

- `challenges/shared/scripts/encoding_detector.py <data>` (peels common layers automatically)

## Solving workflow

1. Grep credentials and management lines.
2. Decode type 7; note hash types for the rest.
3. List weaknesses (telnet, public SNMP, no ACL on VTY).
4. Answer topology questions from interfaces and routes.

**If that fails:**
- Type 0 = plaintext.
- Juniper `$9$` secrets are also reversible (juniper decrypt tools).

## Worked example (verified in the local lab)

`running-config.txt`: an edge router config with an enable secret, two users, SNMP and VTY settings.

Challenge files (`public/14/`): `running-config.txt`

<!-- BEGIN demo-code s14 -->
_File: `challenges/misc/scripts/lab/solves/s14_network_config.py`_

```python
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
```
<!-- END demo-code s14 -->

Output of the verified run:

<!-- BEGIN demo-output s14 -->
```text
$ python3 solves/s14_network_config.py
hostname LAB-EDGE-01
    enable secret 5 $1$mERr$hx5rVt7rPNoS4wqbXKX7m0
    username netops privilege 15 secret 9 $9$nhEmQVczB7dqsO$X.HsgL6x1il0RxkOSSvyQYwucySCt7qFm4v7pqCxkKM
    username backup privilege 1 password 7 07290D6D69120D1C0717341F013C2E2A173A261D191205173E4E564A4E
    snmp-server community publ1c RO
    transport input ssh telnet
    ip address 198.51.100.2 255.255.255.252
    ip address 10.10.20.1 255.255.255.0
[*] Findings: telnet allowed, SNMP community 'publ1c', and a type 7 password
    type 7 decoded: FLAG{type_seven_is_just_xor}
[+] FLAG: FLAG{type_seven_is_just_xor}
```
<!-- END demo-output s14 -->

**Why it works:** `password 7` is obfuscation, not hashing: XOR with the published key string recovers it exactly.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s14 -->
_File: `challenges/misc/scripts/lab/solves/s14_network_config.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 14 Router config from a Kali terminal: grep the risky lines, then decode the Cisco type 7 password in pure bash
# (XOR with the published key string, starting at the offset given by the first two digits).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=14; C=../public/$N/running-config.txt
grep -E 'enable secret|username|snmp-server|transport input|ip address' $C
X='dsfd;kfoA,.iyewrkldJKDHSUBsgvca69834ncxv9873254k;fg87'
enc=$(grep -oP 'password 7 \K\S+' $C); seed=$(( 10#${enc:0:2} )); hex=${enc:2}
for ((i = 0; i < ${#hex} / 2; i++)); do
  k=$(printf '%d' "'${X:$(( (seed + i) % ${#X} )):1}")
  printf "\\x%02x" $(( 16#${hex:2*i:2} ^ k ))
done | xargs -0 printf '%b\n' | tee /tmp/m$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/m$N | head -1)"
```
<!-- END demo-kali s14 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s14 -->
```text
$ bash solves/s14_network_config.sh
enable secret 5 $1$mERr$hx5rVt7rPNoS4wqbXKX7m0
username netops privilege 15 secret 9 $9$nhEmQVczB7dqsO$X.HsgL6x1il0RxkOSSvyQYwucySCt7qFm4v7pqCxkKM
username backup privilege 1 password 7 07290D6D69120D1C0717341F013C2E2A173A261D191205173E4E564A4E
 ip address 198.51.100.2 255.255.255.252
 ip address 10.10.20.1 255.255.255.0
snmp-server community publ1c RO
 transport input ssh telnet
FLAG{type_seven_is_just_xor}
[+] FLAG: FLAG{type_seven_is_just_xor}

[stderr]
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
s14_network_config.sh: line 11: printf: missing hex digit for \x
```
<!-- END demo-kali-output s14 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Trying to crack a type 7 (just decode it).
- Trying to decode type 5/8/9 (they are real hashes).

### Advanced techniques and variations

- Config diffs across backups to find changes.
- Firewall rule shadowing analysis.

## Quick reference

| Clue / situation | First action |
|---|---|
| `password 7` | Decode (XOR table) |
| `secret 5` | hashcat -m 500 |
