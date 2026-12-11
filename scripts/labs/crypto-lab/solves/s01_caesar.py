"""01 Caesar: try all 25 shifts, rank by English letter statistics (chi-squared)."""
from common import pub, step, show, find_flag, done
from lablib import chi_squared

ct = pub("01", "ciphertext.txt").strip()
show("ciphertext", ct)


def shift(s, k):
    return "".join(chr((ord(c) - b + k) % 26 + b) if c.isalpha() else c
                   for c in s for b in [65 if c.isupper() else 97])


step("Brute-force all shifts; lowest chi-squared = most English-like")
ranked = sorted((chi_squared(shift(ct, -k)), k) for k in range(26))
for score, k in ranked[:3]:
    print(f"    shift {k:2d}  chi2={score:7.1f}  {shift(ct, -k)}")
best = shift(ct, -ranked[0][1])
done(find_flag(best))
