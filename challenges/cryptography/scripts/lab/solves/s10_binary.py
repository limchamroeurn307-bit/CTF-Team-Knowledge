"""10 Binary: the bit count tells you the group size (here 7-bit ASCII, not 8)."""
from common import pub, step, show, find_flag, done

bits = pub("10", "bits.txt").strip()
show("length", len(bits))
step("Which group sizes divide the length?")
for g in (5, 6, 7, 8):
    print(f"    {g} bits: {'divides' if len(bits) % g == 0 else 'remainder ' + str(len(bits) % g)}")
step("8-bit decode attempt")
show("8-bit", bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits) - 7, 8)))
step("7-bit decode (ASCII is a 7-bit code)")
txt = "".join(chr(int(bits[i:i + 7], 2)) for i in range(0, len(bits), 7))
show("7-bit", txt)
done(find_flag(txt))
