"""28 Fermat factorisation: p and q are close (|p - q| ~ 2^200 for 512-bit primes), so
n = a^2 - b^2 with a just above sqrt(n). Try a = ceil(sqrt(n)), a+1, ... until a^2 - n is a square."""
import json
from gmpy2 import isqrt, is_square
from Crypto.Util.number import long_to_bytes
from common import pub, step, show, done, find_flag

k = json.loads(pub("28", "pub.json"))
n, e, c = k["n"], k["e"], k["c"]
a = isqrt(n) + 1
for i in range(1, 10**6):
    b2 = a * a - n
    if is_square(b2):
        break
    a += 1
b = isqrt(b2)
p, q = int(a - b), int(a + b)
show("iterations", i)
show("p", p)
assert p * q == n
d = pow(e, -1, (p - 1) * (q - 1))
pt = long_to_bytes(pow(c, d, n))
done(find_flag(pt))
