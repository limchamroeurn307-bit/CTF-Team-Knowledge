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
