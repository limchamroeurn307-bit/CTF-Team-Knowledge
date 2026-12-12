# Network protocol reversing

> **Category:** Reverse Engineering · Dynamic analysis · **Difficulty:** Intermediate · **Owner:** P1 · **Lab demo:** `solves/s18_network_protocol.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Dynamic analysis with gdb](../dynamic-analysis-gdb/README.md) · [Malware-style config extraction](../malware-config-extraction/README.md)
> **Practice first:** exercise R18 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** A client or server speaks a custom binary protocol. Reversing the packet builder/parser lets you craft messages the official client never sends.
- **Objective:** Recover the packet format (header, length, encoding, checksum) and send your own commands.
- **Concepts:** Framing, endianness, checksums, obfuscation (XOR), state machines.
- **Typical difficulty:** Intermediate.

## Recognition

- Binary uses `socket`/`connect`/`send`; a pcap of its traffic.
- Packets start with the same magic byte; a length field matches the payload size.

## Prerequisites

- Big- vs little-endian length fields.
- Common checksums: 8-bit sum, XOR of bytes, CRC32.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Wireshark / tshark | Capture and inspect traffic | `tshark -i lo -f 'port 62018' -x` |
| ncat / socat | Send handcrafted bytes | `printf '\xc7…' \| ncat host port` |
| Ghidra / IDA Free / Binary Ninja | Decompile to C-like code; rename variables as you understand them | Ghidra: *File → Import*, then *Window → Decompile* |
| Python socket / pwntools | Script the protocol | `remote(host, port)` |

### Scripts and automation

- `challenges/misc/scripts/nc_solver_template.py` for line-based services

## Solving workflow

1. Capture or log a normal session.
2. Reverse the send function: field order, sizes, encoding, checksum.
3. Re-implement it and reproduce a normal packet byte for byte.
4. Send the command you need (hidden types, admin commands).

**If that fails:**
- No client binary → infer the format from captures (vary inputs, diff packets).
- Encrypted transport → hook the client before encryption (gdb/Frida).

## Worked example (verified in the local lab)

`client` sends HELLO and STATUS packets to a service on port 62018; a note says command type 3 `getflag` exists but the client can't send it.

Challenge files (`public/18/`): `README.txt`, `client`

<!-- BEGIN demo-code s18 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s18_network_protocol.py`_

```python
"""18 Custom protocol: the client's send_pkt() shows magic 0xC7, type, big-endian length, payload XOR 0x5A and
an 8-bit sum checksum. Build the packet the client can't send (type 3, 'getflag')."""
import socket
from common import pub, sh, run, step, show, done, find_flag

c = pub("18", "client")
show("client run", run(c, "").strip().splitlines())
step("send_pkt() constants from the disassembly")
print("    " + "\n    ".join(l.strip() for l in sh(f"objdump -d -M intel --no-show-raw-insn {c} | awk '/<send_pkt>:/,/^$/' | grep -E '0xc7|0x5a|movzx|add .*al'").splitlines()[:6]))


def packet(t, text):
    d = text.encode()
    return bytes([0xC7, t, len(d) >> 8, len(d) & 0xFF]) + bytes(x ^ 0x5A for x in d) + bytes([sum(d) & 0xFF])


pkt = packet(3, "getflag")
show("packet", pkt.hex())
s = socket.create_connection(("127.0.0.1", 62018))
s.sendall(pkt)
h = s.recv(4); n = (h[2] << 8) | h[3]
body = b""
while len(body) < n + 1:
    body += s.recv(n + 1 - len(body))
reply = bytes(x ^ 0x5A for x in body[:n])
show("reply type / text", f"{h[1]} / {reply.decode()}")
done(find_flag(reply))
```
<!-- END demo-code s18 -->

Output of the verified run:

<!-- BEGIN demo-output s18 -->
```text
$ python3 solves/s18_network_protocol.py
client run: ['server (type 1): HELLO client v1.3, this is RT-LAB1 fw 1.0.7', 'server (type 2): uptime 4 days, 3 clients']
[*] send_pkt() constants from the disassembly
    12d9:	mov    BYTE PTR [rbp-0x140],0xc7
    12e0:	movzx  eax,BYTE PTR [rbp-0x168]
    1329:	movzx  eax,BYTE PTR [rax]
    1339:	xor    edx,0x5a
    1354:	movzx  eax,BYTE PTR [rax]
    1357:	add    BYTE PTR [rbp-0x151],al
    packet: c70300073d3f2e3c363b3dda
    reply type / text: 3 / FLAG{packets_have_grammar_too}
[+] FLAG: FLAG{packets_have_grammar_too}
```
<!-- END demo-output s18 -->

**Why it works:** send_pkt() shows magic 0xC7, type byte, big-endian length, payload XOR 0x5A and an 8-bit sum of the plain payload; the reply uses the same format.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s18 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s18_network_protocol.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 18 Custom protocol from a Kali terminal: build the type-3 packet with printf (XOR 0x5A per byte, 8-bit sum),
# send it with ncat, decode the reply with xxd + bash arithmetic.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=18; cd ../public/$N
./client
objdump -d -M intel --no-show-raw-insn client | awk '/<send_pkt>:/,/^$/' | grep -E '0xc7|0x5a' | head -3
msg=getflag; pkt='\xc7\x03\x00'"$(printf '\\x%02x' ${#msg})"; sum=0
for ((i = 0; i < ${#msg}; i++)); do c=$(printf '%d' "'${msg:i:1}"); pkt+="$(printf '\\x%02x' $(( c ^ 0x5a )))"; sum=$(( (sum + c) & 255 )); done
pkt+="$(printf '\\x%02x' $sum)"; echo "[*] packet: $pkt"
printf "$pkt" | ncat -w 2 127.0.0.1 62018 | xxd -p | tr -d '\n' > /tmp/reply.hex
hex=$(cat /tmp/reply.hex); len=$(( 0x${hex:4:4} ))
for ((i = 0; i < len; i++)); do printf "\\x%02x" $(( 0x${hex:8+2*i:2} ^ 0x5a )); done | xargs -0 printf '%b\n' | tee /tmp/r$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
```
<!-- END demo-kali s18 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s18 -->
```text
$ bash solves/s18_network_protocol.sh
server (type 1): HELLO client v1.3, this is RT-LAB1 fw 1.0.7
server (type 2): uptime 4 days, 3 clients
    12d9:	mov    BYTE PTR [rbp-0x140],0xc7
    1339:	xor    edx,0x5a
[*] packet: \xc7\x03\x00\x07\x3d\x3f\x2e\x3c\x36\x3b\x3d\xda
FLAG{packets_have_grammar_too}
[+] FLAG: FLAG{packets_have_grammar_too}

[stderr]
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
s18_network_protocol.sh: line 13: printf: missing hex digit for \x
```
<!-- END demo-kali-output s18 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Checksum over the encoded bytes instead of the plain ones (here it's the plain payload).
- Little-endian length when the code shifts `n >> 8` first (big-endian).

### Advanced techniques and variations

- Stateful protocols: sequence numbers and session keys from earlier packets.
- Fuzz the parser once you can build valid packets.

## Quick reference

| Clue / situation | First action |
|---|---|
| Same first byte in every packet | Magic: find the builder function |
| Server says bad checksum | Re-check checksum scope and width |
