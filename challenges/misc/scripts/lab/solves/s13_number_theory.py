"""13 Number theory: six congruences with pairwise coprime moduli have exactly one solution below their product
(Chinese Remainder Theorem). Solve it and read x as bytes."""
import re
from sympy.ntheory.modular import crt
from Crypto.Util.number import long_to_bytes
from common import pub, step, show, done, find_flag

pairs = [(int(m), int(r)) for m, r in re.findall(r"x mod (\d+) = (\d+)", pub("13", "lock.txt").read_text())]
show("congruences", len(pairs))
x, N = crt([m for m, _ in pairs], [r for _, r in pairs])
show("product of moduli (bits)", int(N).bit_length())
show("x (bits)", int(x).bit_length())
step("CRT by hand would be: x = sum(r_i * N_i * inverse(N_i, m_i)) mod N, with N_i = N / m_i")
text = long_to_bytes(int(x))
show("bytes", text)
done(find_flag(text))
