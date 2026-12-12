"""32 Wiener's attack: d < n^(1/4)/3, so k/d appears among the continued-fraction convergents of e/n.
For each convergent, compute phi = (e*d - 1)/k and check that it gives integer p, q."""
import json
from gmpy2 import isqrt, is_square
from Crypto.Util.number import long_to_bytes
from common import pub, step, show, done, find_flag

k = json.loads(pub("32", "pub.json"))
n, e, c = k["n"], k["e"], k["c"]
show("e size", f"{e.bit_length()} bits (huge e is the hint for a small d)")


def convergents(a, b):
    h0, h1, k0, k1 = 0, 1, 1, 0
    while b:
        q = a // b
        a, b = b, a - q * b
        h0, h1 = h1, q * h1 + h0
        k0, k1 = k1, q * k1 + k0
        yield h1, k1                                   # (numerator, denominator) = (k, d) candidates


for i, (kk, d) in enumerate(convergents(e, n)):
    if kk == 0 or (e * d - 1) % kk:
        continue
    phi = (e * d - 1) // kk
    s = n - phi + 1                                    # p + q
    disc = s * s - 4 * n
    if disc >= 0 and is_square(disc):
        show(f"convergent #{i}", f"d = {d} ({d.bit_length()} bits)")
        break
done(find_flag(long_to_bytes(pow(c, d, n))))
