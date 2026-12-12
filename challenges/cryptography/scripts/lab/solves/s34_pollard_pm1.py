"""34 Pollard's p-1: if p-1 has only small factors (B-smooth), then a^M = 1 mod p for M = product
of all small prime powers, and gcd(a^M - 1, n) reveals p."""
import json
from math import gcd, log
from sympy import primerange
from Crypto.Util.number import long_to_bytes
from common import pub, step, show, done, find_flag

k = json.loads(pub("34", "pub.json"))
n, e, c = k["n"], k["e"], k["c"]
B = 2**16
step(f"a = 2^M mod n for M = product of prime powers <= 2^520 over primes < {B}")
a = 2
for q in primerange(2, B):
    a = pow(a, q ** int(520 * log(2) / log(q) // 20 + 1), n)     # a few powers of each prime are plenty
p = gcd(a - 1, n)
show("gcd", f"{p.bit_length()}-bit factor" if 1 < p < n else p)
q = n // p
d = pow(e, -1, (p - 1) * (q - 1))
done(find_flag(long_to_bytes(pow(c, d, n))))
