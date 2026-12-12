"""02 Metadata: read every EXIF/XMP field with exiftool, not just the ones image viewers show."""
from common import pub, sh, step, show, done, find_flag

f = pub("02", "photo.jpg")
step("exiftool shows all metadata groups (-a duplicates, -G group names)")
out = sh(f"exiftool -a -G1 {f}")
for line in out.splitlines():
    if any(k in line for k in ("Make", "Model", "Artist", "Description", "Comment", "Date/Time Original", "Modify Date")):
        print("    " + line)
done(find_flag(out))
