"""23 Password cracking with rules: the policy says Word + year + symbol, so mangle the wordlist."""
import hashlib
from common import pub, step, show, done, try_key

target = pub("23", "hash.txt").strip()
words = pub("23", "wordlist.txt").split()
symbols = "!@#$%^&*?."
step(f"{len(words)} words x years 1950-2030 x {len(symbols)} symbols = {len(words) * 81 * len(symbols):,} candidates")
pw = next((cand for w in words for y in range(1950, 2031) for s in symbols
           if hashlib.sha256((cand := f"{w.capitalize()}{y}{s}").encode()).hexdigest() == target), None)
show("password", pw)
done(try_key(hashlib.sha256(("key:" + pw).encode()).digest(), bytes.fromhex(pub("23", "flag.enc").strip())))
