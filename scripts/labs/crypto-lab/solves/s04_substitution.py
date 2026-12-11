"""04 Monoalphabetic substitution: start from frequency order, then hill-climb on quadgram score."""
import random
from collections import Counter
from common import pub, step, show, find_flag, done
from lablib import Quadgrams, letters

ct = pub("04", "ciphertext.txt").strip()
show("ciphertext", ct, 150)
Q = Quadgrams()
ALPHA = "abcdefghijklmnopqrstuvwxyz"


def decrypt(key):       # key[i] = plaintext letter for ciphertext letter ALPHA[i]
    t = str.maketrans(ALPHA + ALPHA.upper(), key + key.upper())
    return ct.translate(t)


step("Initial key: map ciphertext letters by frequency rank onto 'etaoinshrdlcumwfgypbvkjxqz'")
order = [c for c, _ in Counter(letters(ct)).most_common()] + [c for c in ALPHA if c not in letters(ct)]
eng = "etaoinshrdlcumwfgypbvkjxqz"
init = ["?"] * 26
for c, p in zip(order, eng):
    init[ord(c) - 97] = p
key = "".join(init)
show("frequency guess", decrypt(key)[:90])

step("Hill climbing: swap two letters, keep the swap if the quadgram score improves; restart a few times")
rnd = random.Random(1)
best_key, best = key, Q.score(decrypt(key))
for restart in range(6):
    k = list(best_key if restart == 0 else rnd.sample(ALPHA, 26))
    cur = Q.score(decrypt("".join(k)))
    stale = 0
    while stale < 1500:
        i, j = rnd.sample(range(26), 2)
        k[i], k[j] = k[j], k[i]
        s = Q.score(decrypt("".join(k)))
        if s > cur:
            cur, stale = s, 0
        else:
            k[i], k[j] = k[j], k[i]
            stale += 1
    print(f"    restart {restart}: score {cur:.0f}")
    if cur > best:
        best, best_key = cur, "".join(k)
pt = decrypt(best_key)
show("plaintext", pt, 200)
show("ending", pt[-60:])
done(find_flag(pt))
