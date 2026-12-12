"""02 QR codes: scanning fails on an inverted code; invert the colours (and clean up), then decode."""
from common import pub, step, show, done, find_flag
from PIL import Image, ImageOps
from pyzbar.pyzbar import decode

img = Image.open(pub("02", "badge.png")).convert("L")
show("image", f"{img.size} mode {img.mode}")
step("Try to decode as is")
show("results", decode(img))
step("Colours are inverted (white modules on black). Invert and decode again")
res = decode(ImageOps.invert(img))
text = res[0].data.decode() if res else ""
show("decoded", text)
done(find_flag(text))
