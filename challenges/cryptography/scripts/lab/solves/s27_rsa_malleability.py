"""27 Textbook RSA is malleable: Enc(2)*c decrypts to 2m. The oracle refuses c, but not 2^e*c."""
from Crypto.Util.number import long_to_bytes
from common import Remote, step, show, done, find_flag

r = Remote(6027)
n = int(r.recvline().split("=")[1]); e = int(r.recvline().split("=")[1]); c = int(r.recvline().split("=")[1]); r.recvline()
show("decrypt c", r.ask(f"decrypt {c:x}"))
step("Ask for c' = c * 2^e mod n; the answer is 2m; divide by 2")
m2 = int(r.ask(f"decrypt {c * pow(2, e, n) % n:x}"), 16)
pt = long_to_bytes(m2 * pow(2, -1, n) % n)
show("plaintext", pt)
done(find_flag(pt))
