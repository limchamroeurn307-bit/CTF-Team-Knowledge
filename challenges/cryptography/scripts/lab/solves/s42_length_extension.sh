#!/usr/bin/env bash
# 42 SHA-256 length extension. On Kali the usual tool is hash_extender / hashpump (not installed in this lab),
# so a python3 heredoc resumes SHA-256 from the published tag; pwntools tries secret lengths 10-32.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
python3 - <<'PY' | tee /tmp/pt.txt
import struct
from pwn import remote, context
context.log_level = "error"
K = [int(x, 16) for x in """428a2f98 71374491 b5c0fbcf e9b5dba5 3956c25b 59f111f1 923f82a4 ab1c5ed5 d807aa98 12835b01
 243185be 550c7dc3 72be5d74 80deb1fe 9bdc06a7 c19bf174 e49b69c1 efbe4786 0fc19dc6 240ca1cc 2de92c6f 4a7484aa 5cb0a9dc
 76f988da 983e5152 a831c66d b00327c8 bf597fc7 c6e00bf3 d5a79147 06ca6351 14292967 27b70a85 2e1b2138 4d2c6dfc 53380d13
 650a7354 766a0abb 81c2c92e 92722c85 a2bfe8a1 a81a664b c24b8b70 c76c51a3 d192e819 d6990624 f40e3585 106aa070 19a4c116
 1e376c08 2748774c 34b0bcb5 391c0cb3 4ed8aa4a 5b9cca4f 682e6ff3 748f82ee 78a5636f 84c87814 8cc70208 90befffa a4506ceb
 bef9a3f7 c67178f2""".split()]
R = lambda x, n: (x >> n | x << (32 - n)) & 0xFFFFFFFF
def compress(h, blk):
    w = list(struct.unpack(">16I", blk))
    for i in range(16, 64):
        w.append((w[i-16] + (R(w[i-15], 7) ^ R(w[i-15], 18) ^ w[i-15] >> 3) + w[i-7]
                  + (R(w[i-2], 17) ^ R(w[i-2], 19) ^ w[i-2] >> 10)) & 0xFFFFFFFF)
    a, b, c, d, e, f, g, x = h
    for i in range(64):
        t1 = (x + (R(e, 6) ^ R(e, 11) ^ R(e, 25)) + (e & f ^ ~e & g) + K[i] + w[i]) & 0xFFFFFFFF
        t2 = ((R(a, 2) ^ R(a, 13) ^ R(a, 22)) + (a & b ^ a & c ^ b & c)) & 0xFFFFFFFF
        a, b, c, d, e, f, g, x = (t1 + t2) & 0xFFFFFFFF, a, b, c, (d + t1) & 0xFFFFFFFF, e, f, g
    return [(u + v) & 0xFFFFFFFF for u, v in zip(h, (a, b, c, d, e, f, g, x))]
pad = lambda n: b"\x80" + b"\0" * ((55 - n) % 64) + struct.pack(">Q", 8 * n)
r = remote("127.0.0.1", 6042)
msg = bytes.fromhex(r.recvline().decode().split(": ")[1]); tag = r.recvline().decode().split(": ")[1].strip(); r.recvline()
ext = b";admin=true"
for sl in range(10, 33):
    glue = pad(sl + len(msg)); h = list(struct.unpack(">8I", bytes.fromhex(tag)))
    data = ext + pad(sl + len(msg) + len(glue) + len(ext))
    for i in range(0, len(data), 64): h = compress(h, data[i:i + 64])
    r.sendline(f"verify {(msg + glue + ext).hex()} {struct.pack('>8I', *h).hex()}".encode())
    res = r.recvline().decode().strip()
    if res.startswith("valid"):
        print(f"    secret length {sl}: {res}"); break
PY
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
