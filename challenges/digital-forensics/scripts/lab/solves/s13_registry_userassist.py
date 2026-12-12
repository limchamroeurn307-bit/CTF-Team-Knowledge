"""13 Registry: read the regedit export (UTF-16), check autoruns (Run), RecentDocs (UTF-16 hex values) and
UserAssist, whose value names are ROT13-encoded program paths with a run counter."""
import codecs
import re
import struct
from common import pub, step, show, done, find_flag

text = pub("13", "NTUSER_export.reg").read_text(encoding="utf-16")
key = None
for line in text.splitlines():
    if line.startswith("["):
        key = line.strip("[]").split("\\")[-1] if "UserAssist" not in line else "UserAssist"
    elif line.startswith('"') and key == "Run":
        show("Run (autostart)", line)
    elif key == ".pdf" and "=hex:" in line:
        show("RecentDocs .pdf", bytes(int(x, 16) for x in line.split("hex:")[1].split(",")).decode("utf-16-le").rstrip("\0"))
step("UserAssist: value name = ROT13(path), data bytes 4-7 = run count")
found = None
for name, hexdata in re.findall(r'^"([^"]+)"=hex:([0-9a-f,]+)', text.split("UserAssist")[1], re.M):
    path = codecs.decode(name.replace("\\\\", "\\"), "rot13")
    runs = struct.unpack("<I", bytes(int(x, 16) for x in hexdata.split(",")[4:8]))[0]
    print(f"    {runs}x  {path}")
    found = found or find_flag(path)
done(found)
