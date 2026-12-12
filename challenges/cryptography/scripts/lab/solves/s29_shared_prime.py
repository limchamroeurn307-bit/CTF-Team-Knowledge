"""29 Shared primes: two moduli from a bad RNG share a factor; gcd finds it instantly."""
import json
from math import gcd
from Crypto.Util.number import long_to_bytes
from common import pub, step, show, done, find_flag

k = json.loads(pub("29", "keys.json"))
ns, e, idx = k["moduli"], k["e"], k["encrypted_for_index"]
step("gcd of the victim's modulus with every other modulus (batch-GCD for thousands of keys)")
for j, m in enumerate(ns):
    g = gcd(ns[idx], m)
    if j != idx and g > 1:
        show(f"gcd(n[{idx}], n[{j}])", f"{g.bit_length()}-bit common prime")
        break
p, q = g, ns[idx] // g
d = pow(e, -1, (p - 1) * (q - 1))
pt = long_to_bytes(pow(k["c"], d, ns[idx]))
done(find_flag(pt))
