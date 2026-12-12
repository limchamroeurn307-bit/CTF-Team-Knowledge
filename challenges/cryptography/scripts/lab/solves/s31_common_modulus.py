"""31 Common modulus: same m, same n, coprime e1, e2. Bezout: s1*e1 + s2*e2 = 1, so
c1^s1 * c2^s2 = m^(s1*e1 + s2*e2) = m (negative exponents via modular inverses)."""
import json
from sympy import gcdex
from Crypto.Util.number import long_to_bytes
from common import pub, show, done, find_flag

k = json.loads(pub("31", "two_ciphertexts.json"))
n = k["n"]
s1, s2, g = (int(x) for x in gcdex(k["e1"], k["e2"]))
show("Bezout", f"{s1}*{k['e1']} + {s2}*{k['e2']} = {g}")
m = pow(k["c1"], s1, n) * pow(k["c2"], s2, n) % n          # Python handles negative exponents with inverses
done(find_flag(long_to_bytes(m)))
