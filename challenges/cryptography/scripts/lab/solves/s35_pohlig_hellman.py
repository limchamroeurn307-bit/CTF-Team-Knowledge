"""35 Discrete log in a group with smooth order: p-1 factors into primes < 2^20, so Pohlig-Hellman
solves x mod each small factor and combines them with CRT."""
import hashlib
import json
from sympy import factorint
from sympy.ntheory import discrete_log
from common import pub, step, show, done, try_key

d = json.loads(pub("35", "dlp.json"))
p, g, h = d["p"], d["g"], d["h"]
f = factorint(p - 1)
show("p - 1 factors", f"{len(f)} primes, largest {max(f).bit_length()} bits")
step("sympy.discrete_log uses Pohlig-Hellman for smooth orders (Sage: discrete_log(Mod(h,p), Mod(g,p)))")
x = discrete_log(p, h, g)
show("x", x)
done(try_key(hashlib.sha256(str(x).encode()).digest(), bytes.fromhex(d["flag_enc"])))
