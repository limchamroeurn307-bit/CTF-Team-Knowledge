"""04 Embedded files: a ZIP appended after the JPEG's end marker (FF D9). Find signatures, carve, extract."""
from common import pub, workdir, copy, sh, step, show, done, find_flag

w = workdir()
f = copy(pub("04", "cat.jpg"), w)
data = f.read_bytes()
step("The JPEG ends at FF D9, but the file continues")
end = data.find(b"\xff\xd9") + 2
show("file size", len(data))
show("JPEG end marker at", end)
step("Signature scan (what binwalk does): look for known magic bytes after the image")
for name, sig in (("ZIP local header", b"PK\x03\x04"), ("PNG", b"\x89PNG"), ("PDF", b"%PDF"), ("7z", b"7z\xbc\xaf")):
    pos = data.find(sig, end)
    if pos != -1:
        show(name, f"at offset {pos}")
step("Carve with foremost (or simply unzip: it finds the ZIP from its end)")
sh(f"foremost -q -t zip -i {f} -o {w}/carved")
show("foremost carved", sorted(p.name for p in (w / "carved").rglob("*.zip")))
print("    " + sh(f"cd {w} && unzip -o {f.name}").strip().replace("\n", "\n    "))
txt = (w / "secret" / "flag.txt").read_text()
show("secret/flag.txt", txt)
done(find_flag(txt))
