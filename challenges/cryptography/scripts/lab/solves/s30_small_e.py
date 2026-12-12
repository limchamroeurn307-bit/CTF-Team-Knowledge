"""30 Small public exponent without padding: m^3 < n, so c = m^3 exactly and m = cube root of c."""
import json
from gmpy2 import iroot
from Crypto.Util.number import long_to_bytes
from common import pub, show, done, find_flag

k = json.loads(pub("30", "pub.json"))
show("sizes", f"n {k['n'].bit_length()} bits, c {k['c'].bit_length()} bits (c << n: no modular reduction happened)")
m, exact = iroot(k["c"], k["e"])
show("exact cube root", exact)
done(find_flag(long_to_bytes(int(m))))
