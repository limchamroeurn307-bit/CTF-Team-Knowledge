"""44 ECB byte-at-a-time: the server encrypts input || secret. Shift the secret so one unknown byte
sits at the end of a block of our known bytes, then match it against a dictionary of 256 blocks."""
from common import Remote, step, show, done, find_flag

r = Remote(6044)
r.recvline()
enc = lambda b: bytes.fromhex(r.ask("encrypt " + b.hex()))
base = len(enc(b""))
step("Block size: input length at which the ciphertext grows")
for i in range(1, 33):
    if len(enc(b"A" * i)) > base:
        bs = len(enc(b"A" * i)) - base
        break
show("block size", bs)
show("ECB check (identical blocks repeat)", enc(b"A" * 32)[:16] == enc(b"A" * 32)[16:32])
secret = b""
while True:
    pad = b"A" * (bs - 1 - len(secret) % bs)
    blk = len(secret) // bs
    target = enc(pad)[blk * bs:(blk + 1) * bs]
    prefix = (pad + secret)[-(bs - 1):]
    found = next((bytes([c]) for c in range(256) if enc(prefix + bytes([c]))[:bs] == target), None)
    if found is None or found == b"\x01":            # reached the padding
        break
    secret += found
    if secret.endswith(b"}"):
        break
show("secret", secret)
done(find_flag(secret))
