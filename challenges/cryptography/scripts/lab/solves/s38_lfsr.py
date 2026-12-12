"""38 LFSR keystream: the known PEM header gives 168 keystream bits; Berlekamp-Massey finds the
shortest LFSR producing them (length 32), which then generates the rest of the keystream."""
from common import pub, step, show, done, find_flag

ct = pub("38", "flag.pem.enc", "rb")
known = b"-----BEGIN FLAG-----\n"
ks = bytes(a ^ b for a, b in zip(ct, known))
bits = [(byte >> j) & 1 for byte in ks for j in range(8)]          # LSB-first, as the README says
show("known keystream bits", len(bits))


def berlekamp_massey(s):
    c, b, L, m = [1] + [0] * len(s), [1] + [0] * len(s), 0, -1
    for n in range(len(s)):
        d = s[n]
        for i in range(1, L + 1):
            d ^= c[i] & s[n - i]
        if d:
            t = c[:]
            for i in range(n - m, len(s) + 1):
                c[i] ^= b[i - n + m]
            if 2 * L <= n:
                L, m, b = n + 1 - L, n, t
    return L, c[:L + 1]


L, c = berlekamp_massey(bits)
show("linear complexity", L)
step("Extend: s[n] = XOR of c[i] * s[n-i]")
out = bits[:]
while len(out) < len(ct) * 8:
    n = len(out)
    out.append(sum(c[i] & out[n - i] for i in range(1, L + 1)) & 1)
stream = bytes(sum(out[i * 8 + j] << j for j in range(8)) for i in range(len(ct)))
pt = bytes(a ^ b for a, b in zip(ct, stream))
show("plaintext", pt)
done(find_flag(pt))
