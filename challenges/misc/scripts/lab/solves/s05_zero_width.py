"""05 Unicode steganography: zero-width characters inside normal text carry bits."""
import unicodedata
from common import pub, step, show, done, find_flag

text = pub("05", "note.txt").read_text(encoding="utf-8")
step("Visible length vs real length, and which non-printing characters appear")
odd = sorted({c for c in text if unicodedata.category(c) == "Cf"})
show("lengths", f"{len(text)} characters, {sum(1 for c in text if c.isprintable())} printable")
show("format characters", [f"U+{ord(c):04X} {unicodedata.name(c)}" for c in odd])
step("Two different zero-width characters -> bits (U+200B = 0, U+200C = 1), 8 per byte")
bits = "".join("0" if c == "​" else "1" for c in text if c in "​‌")
data = bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8))
show("decoded", data)
done(find_flag(data))
