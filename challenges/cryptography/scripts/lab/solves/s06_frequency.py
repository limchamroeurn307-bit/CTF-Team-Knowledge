"""06 Frequency analysis: classify unknown ciphertexts by statistics, then break the right one."""
from collections import Counter
from common import pub, step, show, find_flag, done
from lablib import index_of_coincidence, chi_squared, letters

step("For each message: index of coincidence (IC) and the most common letters")
info = {}
for name in "ABC":
    t = pub("06", f"mystery_{name}.txt")
    ic = index_of_coincidence(t)
    top = "".join(c for c, _ in Counter(letters(t)).most_common(6))
    info[name] = (t, ic, top)
    print(f"    {name}: IC={ic:.4f}  top letters={top}  chi2 vs English={chi_squared(t):8.1f}")
step("Interpretation: IC ~0.066 = monoalphabetic or transposition; ~0.04 = polyalphabetic")
step("High IC + English letters on top (e,t,a,o...) = transposition (letters unchanged, order changed)")
step("High IC + shifted letters on top = substitution/Caesar  -> the Caesar one is the one to shift")
caesar = min((n for n in "ABC" if info[n][1] > 0.06), key=lambda n: -chi_squared(info[n][0]))
show("Caesar-like message", caesar)
t = info[caesar][0]
top = info[caesar][2][0]
k = (ord(top) - ord("e")) % 26
show("most common letter -> 'e' gives shift", k)


def unshift(s, k):
    return "".join(chr((ord(c) - b - k) % 26 + b) if c.isalpha() else c for c in s for b in [65 if c.isupper() else 97])


pt = unshift(t, k)
show("decrypted (end)", pt[-60:])
part1 = pt[pt.index("FLAG{"):].strip()
rest = pub("06", "README.txt").split("flag is: ")[1].strip()
show("flag part 1 + README part", (part1, rest))
done(find_flag(part1 + rest))
