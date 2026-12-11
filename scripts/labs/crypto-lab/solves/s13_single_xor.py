"""13 Single-byte XOR: 255 possible keys; score each result as English text."""
from common import pub, step, show, find_flag, done
from lablib import printable_score

ct = bytes.fromhex(pub("13", "ciphertext.hex").strip())
show("ciphertext", ct.hex()[:64] + "...")
step("Try every key 1..255, score plaintexts (letters/space good, non-printable bad)")
ranked = sorted(((printable_score(bytes(b ^ k for b in ct)), k) for k in range(1, 256)), reverse=True)
for s, k in ranked[:3]:
    print(f"    key 0x{k:02x} score {s:6.1f}  {bytes(b ^ k for b in ct)[:40]!r}")
k = ranked[0][1]
pt = bytes(b ^ k for b in ct)
done(find_flag(pt))
