"""19 Firmware: read the vendor header, find the gzip'd filesystem by its magic bytes, unpack it, then decode the
admin password with the key from the web interface's Lua code."""
import base64
import gzip
import io
import re
import struct
import tarfile
import zlib
from common import pub, step, show, done, find_flag

fw = pub("19", "firmware.bin").read_bytes()
magic, ver, model, size, crc, hdr = struct.unpack("<6sH16sIII", fw[:36])
show("header", f"{magic!r} v{ver >> 8}.{ver & 0xff} model {model.rstrip(b'\\0').decode()} body {size} B, crc ok: {zlib.crc32(fw[hdr:]) == crc}")
step("Search for gzip magic 1f 8b 08 (what binwalk does)")
offs = [m.start() for m in re.finditer(b"\x1f\x8b\x08", fw)]
show("gzip at", [hex(o) for o in offs])
tar = tarfile.open(fileobj=io.BytesIO(gzip.decompress(fw[offs[0]:])))
print("    " + "\n    ".join(m.name for m in tar.getmembers()))
cfg = tar.extractfile("rootfs/etc/config/admin.cfg").read().decode()
lua = tar.extractfile("rootfs/www/cgi-bin/login.lua").read().decode()
show("admin.cfg", cfg.strip().splitlines())
key = re.search(r'KEY = "([^"]+)"', lua).group(1).encode()
show("key from login.lua", key)
raw = base64.b64decode(re.search(r"password_enc=(\S+)", cfg).group(1))
pw = bytes(c ^ key[i % len(key)] for i, c in enumerate(raw))
show("admin password", pw)
done(find_flag(pw))
