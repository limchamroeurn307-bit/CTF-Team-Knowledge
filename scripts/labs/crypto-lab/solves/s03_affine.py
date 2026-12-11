"""03 Affine: the known prefix 'FLAG' gives linear equations mod 26 -> solve for a and b."""
from itertools import combinations
from math import gcd
from common import pub, step, show, find_flag, done

ct = pub("03", "ciphertext.txt").strip()
show("ciphertext", ct)
idx = lambda c: ord(c.upper()) - 65

step("Known plaintext 'FLAG' lines up with the first 4 ciphertext letters. E(x) = a*x + b (mod 26)")
pairs = [(idx(p), idx(c)) for p, c in zip("FLAG", ct[:4])]
show("(plain, cipher) pairs", pairs)
step("Subtracting two equations: (x1-x2)*a = y1-y2 (mod 26). Need gcd(x1-x2, 26) = 1 to divide")
for (x1, y1), (x2, y2) in combinations(pairs, 2):
    dx, dy = (x1 - x2) % 26, (y1 - y2) % 26
    print(f"    x1-x2 = {dx:2d}  gcd(.,26) = {gcd(dx, 26)}", "<- usable" if gcd(dx, 26) == 1 else "(not invertible)")
    if gcd(dx, 26) == 1:
        a = dy * pow(dx, -1, 26) % 26
        b = (y1 - a * x1) % 26
        break
show("a, b", (a, b))
ainv = pow(a, -1, 26)
pt = "".join(chr((ainv * (idx(c) - b)) % 26 + (65 if c.isupper() else 97)) if c.isalpha() else c for c in ct)
show("decrypted", pt)
done(find_flag(pt))
