"""40 Many-time pad: CTR with a reused nonce gives every message the same keystream. For each column
pick the keystream byte that turns all messages into lowercase text/spaces (spaces score highest)."""
from common import pub, step, show, done, find_flag

cts = [bytes.fromhex(l) for l in pub("40", "messages.txt").split()]
show("messages", f"{len(cts)}, lengths {min(map(len, cts))}-{max(map(len, cts))}")


FREQ = b" etaoinshrdlcumwfgypbvkjxqz"


def score(b):
    if b in FREQ:
        return 30 - FREQ.index(b)                    # space and common letters score highest
    return 1 if 32 <= b < 127 else -50


step("Statistics: per column, the keystream byte that makes the column look most like English")
ks = bytearray()
for col in range(max(map(len, cts))):
    column = [c[col] for c in cts if len(c) > col]
    ks.append(max(range(256), key=lambda k: sum(score(b ^ k) for b in column)))
step("Crib: one line should start with 'flag: FLAG{'. Try it at the start of each line and keep the line "
     "where it turns the same columns of all other lines into lowercase words; fixes the first columns")
crib = b"flag: FLAG{"
best = max(((sum(score(c[j] ^ cc[j] ^ crib[j]) for c in cts for j in range(len(crib)) if len(c) > j), li)
            for li, cc in enumerate(cts)))
li = best[1]
for j in range(len(crib)):
    ks[j] = cts[li][j] ^ crib[j]
pts = [bytes(a ^ b for a, b in zip(c, ks)) for c in cts]
for p in pts[:3] + pts[-1:]:
    print("    " + p.decode(errors="replace"))
done(find_flag(pts[-1]) or next((find_flag(p) for p in pts if find_flag(p)), None))
