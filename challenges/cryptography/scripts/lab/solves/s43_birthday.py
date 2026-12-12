"""43 Birthday attack: a 32-bit hash collides after about 2^16 random inputs (sqrt of 2^32)."""
import hashlib
import random
from common import Remote, step, show, done, find_flag

rnd = random.Random(43)   # seeded only so the documented output is reproducible; os.urandom works the same
seen = {}
n = 0
while True:
    m = rnd.randbytes(8)
    h = hashlib.sha256(m).digest()[:4]
    n += 1
    if h in seen and seen[h] != m:
        break
    seen[h] = m
show("tries", f"{n:,} (expected about {int((2 ** 32) ** 0.5):,})")
show("collision", f"{seen[h].hex()} / {m.hex()} -> {h.hex()}")
r = Remote(6043)
r.recvline()
res = r.ask(f"submit {seen[h].hex()} {m.hex()}")
show("server", res)
done(find_flag(res))
