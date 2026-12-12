"""01 File signatures: `file` says "data"; the structure (and a filename inside) shows a ZIP with wiped magic bytes."""
from common import pub, workdir, copy, sh, step, show, done, find_flag

w = workdir()
f = copy(pub("01", "evidence.dat"), w)
step("Identify: file + first bytes")
show("file", sh(f"file {f}").split(":", 1)[1])
print("    " + sh(f"xxd {f} | head -3").replace("\n", "\n    ").rstrip())
step("Byte 4 onward matches a ZIP local header (version 0x14, flags, method, time, date, sizes, name 'notes/flag.txt')")
step("Signature search: central directory 'PK\\x01\\x02' is intact; end-of-central-directory 'PK\\x05\\x06' is missing")
data = bytearray(f.read_bytes())
show("PK\\x01\\x02 at", data.find(b"PK\x01\x02"))
show("PK\\x05\\x06 at", data.find(b"PK\x05\x06"))
cd = data.find(b"PK\x01\x02")
# EOCD is the last 22 bytes of a ZIP without a comment
eocd = len(data) - 22
show("bytes at len-22 (expected EOCD)", data[eocd:eocd + 4].hex())
step("Repair: restore PK\\x03\\x04 at 0 and PK\\x05\\x06 at len-22")
data[0:4] = b"PK\x03\x04"
data[eocd:eocd + 4] = b"PK\x05\x06"
fixed = w / "evidence_fixed.zip"
fixed.write_bytes(bytes(data))
show("file", sh(f"file {fixed}").split(":", 1)[1])
print("    " + sh(f"cd {w} && unzip -o {fixed.name}").replace("\n", "\n    ").rstrip())
txt = (w / "notes" / "flag.txt").read_text()
show("notes/flag.txt", txt)
done(find_flag(txt))
