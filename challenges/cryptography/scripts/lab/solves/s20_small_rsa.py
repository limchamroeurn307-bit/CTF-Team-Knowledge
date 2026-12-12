"""20 Small RSA modulus: n is 88 bits, so factoring it is instant; then compute d and decrypt."""
import json
from Crypto.Util.number import long_to_bytes
from sympy import factorint
from common import pub, step, show, done, find_flag

d = json.loads(pub("20", "pubkey_and_ciphertexts.json"))
n, e = d["n"], d["e"]
show("n", f"{n} ({n.bit_length()} bits)")
step("Factor n (sympy factorint; Pollard rho / ECM inside). factordb.com or yafu for bigger n")
p, q = factorint(n)
show("p, q", f"{p}, {q}")
dd = pow(e, -1, (p - 1) * (q - 1))
pt = b"".join(long_to_bytes(pow(c, dd, n)) for c in d["c"])
show("plaintext", pt)
done(find_flag(pt))
