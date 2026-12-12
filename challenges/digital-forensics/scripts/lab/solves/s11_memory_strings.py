"""11 Memory image: `strings` only finds 1-byte (ASCII) text; Windows and many apps keep UTF-16LE ("wide")
strings in RAM. Search both encodings, with offsets, and look at the context around hits."""
import re
from common import pub, sh, step, show, done, find_flag

m = pub("11", "memdump.raw")
data = m.read_bytes()
show("image", f"{len(data) // 1024 // 1024} MB")
step("ASCII strings: process command lines, environment, shell history, but no flag")
for pat in [rb"nc -lvnp[^\0]*", rb"HISTFILE=[^\0]*", rb"wget [^\n]*", rb"CTF\{[^}]*\}"]:
    for mm in re.finditer(pat, data):
        print(f"    {mm.start():#09x}  {mm.group().decode()}")
show("ASCII 'FLAG{' hits", len(re.findall(rb"FLAG\{", data)))
step("UTF-16LE strings (what `strings -el` shows)")
wide = re.finditer(rb"(?:[\x20-\x7e]\x00){6,}", data)
hits = [(w.start(), w.group().decode("utf-16-le")) for w in wide]
for off, s in hits:
    print(f"    {off:#09x}  {s}")
flag = next(find_flag(s) for _, s in hits if find_flag(s))
done(flag)
