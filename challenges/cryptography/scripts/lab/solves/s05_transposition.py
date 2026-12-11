"""05 Columnar transposition: try every column count and column order; rank by quadgram score."""
from itertools import permutations
from common import pub, step, show, find_flag, done
from lablib import Quadgrams

ct = pub("05", "ciphertext.txt").strip()
show("ciphertext", ct)
Q = Quadgrams()


def decrypt(ct, order):
    cols = len(order)
    rows = len(ct) // cols
    chunks = {k: ct[i * rows:(i + 1) * rows] for i, k in enumerate(order)}   # column k written i-th
    return "".join(chunks[c][r] for r in range(rows) for c in range(cols))


step("Column count must divide the length (padded with 'x'); try 2..7 columns, all orders")
results = []
for cols in range(2, 8):
    if len(ct) % cols:
        continue
    for order in permutations(range(cols)):
        pt = decrypt(ct, order)
        results.append((Q.score(pt.replace("_", " ")), cols, order, pt))
results.sort(reverse=True)
show("candidates tried", len(results))
for s, cols, order, pt in results[:3]:
    print(f"    cols={cols} order={order} score={s:.0f}  {pt[:60]}")
pt = results[0][3]
show("best", pt)
done(find_flag(pt))
