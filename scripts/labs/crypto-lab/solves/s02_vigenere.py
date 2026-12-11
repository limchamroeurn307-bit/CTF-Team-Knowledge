"""02 Vigenere: find the key length with the index of coincidence, then solve each column as a Caesar."""
from common import pub, step, show, find_flag, done
from lablib import letters, index_of_coincidence, chi_squared

ct = pub("02", "ciphertext.txt").strip()
L = letters(ct)
show("ciphertext", ct, 120)

step("Average IC of the columns for each candidate key length (English ~0.066, random ~0.038)")
scores = []
for n in range(1, 16):
    ic = sum(index_of_coincidence(L[i::n]) for i in range(n)) / n
    scores.append((ic, n))
    print(f"    len {n:2d}: IC={ic:.4f}")
keylen = next(n for ic, n in sorted(scores, key=lambda x: x[1]) if ic > 0.06)   # smallest length that looks English
show("key length", keylen)

step("Each column is a Caesar cipher: pick the shift with the lowest chi-squared")
key = ""
for i in range(keylen):
    col = L[i::keylen]
    best = min(range(26), key=lambda k: chi_squared("".join(chr((ord(c) - 97 - k) % 26 + 97) for c in col)))
    key += chr(best + 97)
show("key", key)

out, j = [], 0
for c in ct:
    if c.isalpha():
        b = 65 if c.isupper() else 97
        out.append(chr((ord(c) - b - (ord(key[j % keylen]) - 97)) % 26 + b))
        j += 1
    else:
        out.append(c)
pt = "".join(out)
show("plaintext (end)", pt[-80:])
done(find_flag(pt))
