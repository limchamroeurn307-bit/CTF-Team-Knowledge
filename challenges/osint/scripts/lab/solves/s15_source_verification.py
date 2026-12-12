"""15 Source verification: match the viral image to the candidates with a perceptual hash, then compare
metadata and resolution: the original is the earliest, largest, camera-made version."""
import subprocess
from PIL import Image
from common import pub, step, show, done, find_flag


def dhash(img, n=8):
    g = img.convert("L").resize((n + 1, n)); px = g.load()
    return [px[c, r] > px[c + 1, r] for r in range(n) for c in range(n)]


dist = lambda a, b: sum(x != y for x, y in zip(a, b))
viral = Image.open(pub("15", "viral.jpg"))
show("viral.jpg", f"{viral.size}, EXIF tags: {len(viral.getexif())}")
cands = sorted(pub("15", "candidates").glob("*.jpg"))
step("dHash distance to viral.jpg (0 = same picture, > 20 = different)")
for c in cands:
    meta = subprocess.run(["exiftool", "-s3", "-Artist", "-ModifyDate", "-Software", "-Model", str(c)], capture_output=True, text=True).stdout.split("\n")
    print(f"    {c.name}: distance {dist(dhash(viral), dhash(Image.open(c))):2}  size {Image.open(c).size}  exif {[m for m in meta if m]}")
step("photo_b is identical but an Instagram re-upload. Is it a crop of photo_a? Search crops of a (downscaled 4x)")
a, b = Image.open(cands[0]).reduce(4), dhash(Image.open(cands[1]))
best = min((dist(b, dhash(a.crop((x, y, x + w, y + round(w / 1.4286))))), x * 4, y * 4, w * 4)
           for w in range(200, 301, 5) for x in range(0, 301 - w, 5) for y in range(0, 201 - round(w / 1.4286), 5))
show("best crop of photo_a", f"distance {best[0]} at x={best[1]}, y={best[2]}, width {best[3]}")
artist = subprocess.run(["exiftool", "-s3", "-Artist", str(cands[0])], capture_output=True, text=True).stdout.strip()
show("original: photo_a (2025-11-02, full frame, camera model) by", artist)
done(find_flag("FLAG{" + artist.lower().replace(" ", "_") + "}"))
