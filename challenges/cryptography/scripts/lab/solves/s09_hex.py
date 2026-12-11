"""09 Hexadecimal: decoding hex 'as read' gives garbage when the data is little-endian words."""
import struct
from common import pub, step, show, find_flag, done

words = pub("09", "dump.txt").split()
show("words", " ".join(words[:4]) + " ...")
step("Naive: concatenate the hex digits")
naive = bytes.fromhex("".join(w[2:] for w in words))
show("naive", naive)
step("x86 stores uint32 little-endian: reverse the bytes of each word")
fixed = b"".join(struct.pack("<I", int(w, 16)) for w in words)
show("little-endian", fixed)
done(find_flag(fixed))
