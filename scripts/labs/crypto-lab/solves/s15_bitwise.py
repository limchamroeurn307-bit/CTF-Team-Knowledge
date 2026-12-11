"""15 Bitwise transformations: invert each step of encrypt.py in reverse order."""
from common import pub, step, show, find_flag, done

out = bytes.fromhex(pub("15", "output.hex").strip())
show("encrypt.py", pub("15", "encrypt.py"), 400)
step("Forward: x = ch ^ (7i) -> rol(x,3) -> swap nibbles. Reverse: swap nibbles -> ror(x,3) -> ^ (7i)")


def ror(x, n):
    return ((x >> n) | (x << (8 - n))) & 0xFF


dec = []
for i, y in enumerate(out):
    x = ((y & 0x0F) << 4) | (y >> 4)       # nibble swap is its own inverse
    x = ror(x, 3)                          # inverse of rol 3
    dec.append(x ^ (i * 7 & 0xFF))         # XOR is its own inverse
pt = bytes(dec)
show("decrypted", pt)
done(find_flag(pt))
