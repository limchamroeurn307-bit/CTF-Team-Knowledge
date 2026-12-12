#!/usr/bin/env bash
# 44 ECB byte-at-a-time with pwntools: line up one unknown byte at the end of a block, then match it
# against the 256 possible blocks.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
python3 - <<'PY' | tee /tmp/pt.txt
from pwn import remote, context
context.log_level = "error"
r = remote("127.0.0.1", 6044); r.recvline()
enc = lambda b: (r.sendline(b"encrypt " + b.hex().encode()), bytes.fromhex(r.recvline().decode()))[1]
base = len(enc(b""))
bs = next(len(enc(b"A" * i)) - base for i in range(1, 33) if len(enc(b"A" * i)) > base)
print(f"    block size {bs}, repeated blocks for 32 x A: {enc(b'A' * 32)[:16] == enc(b'A' * 32)[16:32]}")
s = b""
while not s.endswith(b"}"):
    p = b"A" * (bs - 1 - len(s) % bs); k = len(s) // bs
    target = enc(p)[k * bs:(k + 1) * bs]
    pre = (p + s)[-(bs - 1):]
    s += next(bytes([c]) for c in range(256) if enc(pre + bytes([c]))[:bs] == target)
print(s.decode())
PY
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/pt.txt | head -1)"
