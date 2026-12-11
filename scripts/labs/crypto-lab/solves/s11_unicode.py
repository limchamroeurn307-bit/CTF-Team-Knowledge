"""11 ASCII and Unicode: decimal codes, \\u escapes and fullwidth characters, normalised with NFKC."""
import codecs
import unicodedata
from common import pub, step, show, find_flag, done

msg = pub("11", "message.txt").strip()
show("message", msg)
parts = [p.strip() for p in msg.split("|")]
step("Part 1: space-separated decimal -> ASCII")
p1 = "".join(chr(int(x)) for x in parts[0].split())
step("Part 2: \\uXXXX escapes -> unicode_escape codec")
p2 = codecs.decode(parts[1], "unicode_escape")
step("Part 3: fullwidth forms (U+FF01..U+FF5E) look like ASCII but aren't; NFKC maps them back")
show("part 3 code points", [hex(ord(c)) for c in parts[2][:4]])
p3 = unicodedata.normalize("NFKC", parts[2])
p4 = chr(int(parts[3]))
for i, p in enumerate((p1, p2, p3, p4), 1):
    show(f"part {i}", p)
flag = p1 + p2 + p3 + p4
done(find_flag(flag))
