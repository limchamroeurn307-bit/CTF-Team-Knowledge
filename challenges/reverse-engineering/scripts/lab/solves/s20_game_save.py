"""20 Game save editing: the struct layout and the CRC-32 polynomial (0xEDB88320) come from the binary.
Set gold to 1,000,000 in a copy, recompute the CRC (zlib.crc32 is the same function), load it."""
import shutil
import struct
import zlib
from common import pub, sh, run, step, show, done, find_flag

g = pub("20", "game")
show("polynomial in the code", sh(f"objdump -d -M intel {g} | grep -o '0xedb88320' | head -1").strip())
show("original run", run(g, "").strip().splitlines())
save = pub("20", "save.dat").read_bytes()
magic, ver, lvl, gold = struct.unpack("<4sHHI", save[:12])
show("save fields", f"magic {magic} version {ver} level {lvl} gold {gold} name {save[12:28].rstrip(b'\\0')} crc {save[28:32].hex()}")
show("crc matches zlib.crc32", struct.unpack("<I", save[28:])[0] == zlib.crc32(save[:28]))
work = pub("20").parent / "20-edit"
shutil.rmtree(work, ignore_errors=True); work.mkdir(); shutil.copy(g, work / "game")
rec = save[:8] + struct.pack("<I", 1_000_000) + save[12:28]
(work / "save.dat").write_bytes(rec + struct.pack("<I", zlib.crc32(rec)))
step("gold = 1000000, new CRC appended")
out = run(work / "game", "")
show("edited run", out.strip().splitlines())
shutil.rmtree(work)
done(find_flag(out))
