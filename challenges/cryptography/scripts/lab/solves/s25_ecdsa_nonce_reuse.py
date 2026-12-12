"""25 ECDSA nonce reuse: equal r values mean the same k. From two signatures:
k = (z1 - z2) / (s1 - s2),  d = (s1*k - z1) / r   (mod n)."""
import hashlib
import json
from common import pub, step, show, done, try_key

N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141     # secp256k1 group order
c = json.loads(pub("25", "signatures.json"))
(s1, s2) = c["signatures"]
show("r values equal", s1["r"] == s2["r"])
z = lambda m: int.from_bytes(hashlib.sha256(m.encode()).digest(), "big")
z1, z2 = z(s1["msg"]), z(s2["msg"])
k = (z1 - z2) * pow(s1["s"] - s2["s"], -1, N) % N
d = (s1["s"] * k - z1) * pow(s1["r"], -1, N) % N
show("private key d", hex(d))
done(try_key(hashlib.sha256(str(d).encode()).digest(), bytes.fromhex(c["flag_enc"])))
