#!/usr/bin/env bash
# 41 CBC padding oracle with pwntools (preinstalled on Kali). padbuster does the same for HTTP targets;
# this oracle is a raw TCP service, so a short script is the practical tool.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
python3 - <<'PY' | tee /tmp/pt.txt
from pwn import remote, context
context.log_level = "error"
r = remote("127.0.0.1", 6041)
blob = bytes.fromhex(r.recvline().decode().split(": ")[1]); r.recvline()
B = [blob[i:i + 16] for i in range(0, len(blob), 16)]
ok = lambda prev, cur: (r.sendline(b"check " + (prev + cur).hex().encode()), r.recvline().strip() == b"ok")[1]
pt = b""
for k in range(1, len(B)):
    inter = bytearray(16)
    for pad in range(1, 17):
        i = 16 - pad
        for g in range(256):
            f = bytearray(16); f[i] = g
            for j in range(i + 1, 16): f[j] = inter[j] ^ pad
            if ok(bytes(f), B[k]):
                if pad == 1:
                    f[i - 1] ^= 1                       # make sure it was really \x01
                    if not ok(bytes(f), B[k]): continue
                inter[i] = g ^ pad; break
    pt += bytes(a ^ b for a, b in zip(inter, B[k - 1]))
print(pt[:-pt[-1]].decode())
PY
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
