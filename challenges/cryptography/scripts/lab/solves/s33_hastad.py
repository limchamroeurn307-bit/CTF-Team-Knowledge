"""33 Hastad broadcast: the same m sent with e = 3 to three moduli. CRT combines the three
ciphertexts into m^3 mod (n1 n2 n3); since m^3 < n1 n2 n3, an integer cube root gives m."""
import json
from gmpy2 import iroot
from sympy.ntheory.modular import crt
from Crypto.Util.number import long_to_bytes
from common import pub, step, show, done, find_flag

keys = json.loads(pub("33", "broadcast.json"))
ns, cs = [k["n"] for k in keys], [k["c"] for k in keys]
x, N = crt(ns, cs)
show("combined modulus", f"{int(N).bit_length()} bits")
m, exact = iroot(int(x), 3)
show("exact cube root", exact)
done(find_flag(long_to_bytes(int(m))))
