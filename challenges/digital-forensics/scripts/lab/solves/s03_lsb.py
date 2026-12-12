"""03 LSB steganography: collect the least significant bit of each channel and look for text."""
from common import pub, step, show, done, find_flag
from PIL import Image

img = Image.open(pub("03", "holiday.png")).convert("RGB")
px = list(img.get_flattened_data() if hasattr(img, "get_flattened_data") else img.getdata())
show("image", f"{img.size[0]}x{img.size[1]} {img.mode}")
step("Try the LSB plane of each channel (and all three interleaved), bits MSB-first, row by row")
cands = {"R": [p[0] & 1 for p in px], "G": [p[1] & 1 for p in px], "B": [p[2] & 1 for p in px],
         "RGB": [c & 1 for p in px for c in p]}
best = None
for name, bits in cands.items():
    data = bytes(int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, 8 * 400, 8))
    printable = sum(32 <= b < 127 for b in data[:64])
    print(f"    {name:3}: {printable:2}/64 printable  {data[:40]!r}")
    if find_flag(data):
        best = data
done(find_flag(best))
