"""14 Repeating-key XOR: guess the key size with normalised Hamming distance, then solve each
column as single-byte XOR."""
import base64
from common import pub, step, show, find_flag, done
from lablib import printable_score

ct = base64.b64decode(pub("14", "ciphertext.b64"))
show("ciphertext bytes", len(ct))


def hamming(a, b):
    return sum(bin(x ^ y).count("1") for x, y in zip(a, b))


step("Normalised Hamming distance averaged over up to 30 consecutive block pairs (lowest = likely keysize)")
scores = []
for ks in range(2, 41):
    blocks = [ct[i:i + ks] for i in range(0, len(ct) - ks + 1, ks)][:31]
    d = sum(hamming(blocks[i], blocks[i + 1]) for i in range(len(blocks) - 1)) / ((len(blocks) - 1) * ks)
    scores.append((d, ks))
scores.sort()
for d, ks in scores[:5]:
    print(f"    keysize {ks:2d}: {d:.3f}")

step("Solve each column as single-byte XOR for the top candidates")
cands = []
for _, ks in scores[:5]:
    key = bytes(max(range(256), key=lambda k: printable_score(bytes(b ^ k for b in ct[i::ks]))) for i in range(ks))
    pt = bytes(b ^ key[i % ks] for i, b in enumerate(ct))
    cands.append((printable_score(pt) / len(pt), ks, key))
    print(f"    keysize {ks:2d}: key={key!r} score/byte={cands[-1][0]:.2f}")
step("Multiples of the true size score almost as well (but have fewer bytes per column, so more errors).")
step("Pick the SHORTEST candidate scoring within 3% of the best: its columns have the most bytes, so fewest errors")
best = max(c[0] for c in cands)
key = min((c for c in cands if c[0] >= best * 0.97), key=lambda c: c[1])[2]
pt = bytes(b ^ key[i % len(key)] for i, b in enumerate(ct))
show("key", key)
show("plaintext end", pt[-60:])
done(find_flag(pt))
