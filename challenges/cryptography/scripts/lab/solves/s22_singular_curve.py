"""22 Singular "elliptic" curve: recover a and b from the two points; a = b = 0 gives the cusp
y^2 = x^3, whose group maps to (GF(p), +) by (x, y) -> x/y. There the discrete log is a division."""
import hashlib
import json
from common import pub, step, show, done, try_key

c = json.loads(pub("22", "challenge.json"))
p, (xP, yP), (xQ, yQ) = c["p"], c["P"], c["Q"]
step("Two points on y^2 = x^3 + ax + b give two linear equations in a and b")
a = ((yP**2 - xP**3) - (yQ**2 - xQ**3)) * pow(xP - xQ, -1, p) % p
b = (yP**2 - xP**3 - a * xP) % p
show("a, b", f"{a}, {b}")
show("discriminant 4a^3 + 27b^2 mod p", (4 * a**3 + 27 * b**2) % p)
step("Discriminant 0 and a = b = 0: cusp. phi(x, y) = x / y turns point addition into addition mod p")
phi = lambda x, y: x * pow(y, -1, p) % p
d = phi(xQ, yQ) * pow(phi(xP, yP), -1, p) % p
show("d", d)
done(try_key(hashlib.sha256(str(d).encode()).digest(), bytes.fromhex(c["flag_enc"])))
