"""21 Diffie-Hellman with unchecked public keys: A = p-1 has order 2, so the shared secret
s = (p-1)^b is 1 or p-1 whatever the server's secret b is."""
import hashlib
from common import Remote, step, show, done, try_key

r = Remote(6021)
p = int(r.recvline().split("=")[1]); r.recvline(); r.recvline(); r.recvline()
step("0 and 1 are rejected, but p-1 (= -1 mod p) is not")
ct = bytes.fromhex(r.ask(f"A {p - 1}"))
flag = None
for s in (1, p - 1):
    flag = try_key(hashlib.sha256(str(s).encode()).digest(), ct)
    if flag:
        show("shared secret", "1" if s == 1 else "p-1")
        break
done(flag)
