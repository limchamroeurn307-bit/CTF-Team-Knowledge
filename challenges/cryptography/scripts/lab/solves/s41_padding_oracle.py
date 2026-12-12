"""41 CBC padding oracle: 'ok'/'bad padding' reveals whether a decrypted block ends in valid PKCS#7.
Forge the previous block byte by byte to learn each intermediate value D(C)[i], then P = D(C) XOR C_prev."""
from common import Remote, step, show, done, find_flag

r = Remote(6041)
blob = bytes.fromhex(r.recvline().split(": ")[1]); r.recvline()
blocks = [blob[i:i + 16] for i in range(0, len(blob), 16)]
show("blocks", f"IV + {len(blocks) - 1} ciphertext blocks")
oracle = lambda prev, cur: r.ask("check " + (prev + cur).hex()) == "ok"
pt = b""
for bi in range(1, len(blocks)):
    inter = bytearray(16)
    for pad in range(1, 17):
        i = 16 - pad
        for g in range(256):
            fake = bytearray(16)
            fake[i] = g
            for j in range(i + 1, 16):
                fake[j] = inter[j] ^ pad
            if oracle(bytes(fake), blocks[bi]):
                if pad == 1:                              # rule out an accidental \x02\x02 ending
                    fake[i - 1] ^= 1
                    if not oracle(bytes(fake), blocks[bi]):
                        continue
                inter[i] = g ^ pad
                break
    pt += bytes(a ^ b for a, b in zip(inter, blocks[bi - 1]))
    print(f"    block {bi}: {pt[-16:]!r}")
pt = pt[:-pt[-1]]
show("plaintext", pt)
done(find_flag(pt))
