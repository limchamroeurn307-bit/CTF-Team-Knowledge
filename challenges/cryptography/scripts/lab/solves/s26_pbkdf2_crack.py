"""26 Slow hash, weak parameters: PBKDF2 with 1,000 iterations and a word+year policy is crackable."""
import hashlib
import time
from common import pub, step, show, done, try_key

algo, it, salt, h = pub("26", "hash.txt").strip().split("$")
show("format", f"{algo}, {it} iterations, salt {salt}")
words = pub("26", "wordlist.txt").split()
step(f"{len(words)} words x years 1950-2026 = {len(words) * 77} PBKDF2 computations")
t0 = time.time()
pw = next((cand for w in words for y in range(1950, 2027)
           if hashlib.pbkdf2_hmac("sha256", (cand := f"{w}{y}").encode(), salt.encode(), int(it)).hex() == h), None)
show("password", f"{pw} ({time.time() - t0:.1f}s)")
done(try_key(hashlib.sha256(pw.encode()).digest(), bytes.fromhex(pub("26", "flag.enc").strip())))
