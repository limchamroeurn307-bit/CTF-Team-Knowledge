#!/usr/bin/env python3
"""qr_decode.py - decode QR codes and barcodes, retrying with common fixes when a plain scan fails.

    python3 qr_decode.py badge.png
    python3 qr_decode.py frames/*.png          # many images

Tries: original, inverted colours, black/white threshold, 2x/4x upscaling, rotations, adding a
white border (quiet zone). Needs Pillow + pyzbar (`pip install pillow pyzbar`; Linux also
`apt install libzbar0`). Damaged codes (missing finder patterns) need manual repair: redraw the
three corner squares, then scan again.
"""
import argparse
import sys

from PIL import Image, ImageOps

try:
    from pyzbar.pyzbar import decode
except ImportError:
    sys.exit("pip install pyzbar (and apt install libzbar0)")


def variants(img):
    g = img.convert("L")
    yield "original", g
    yield "inverted", ImageOps.invert(g)
    for t in (64, 128, 192):
        bw = g.point(lambda v, t=t: 255 if v > t else 0)
        yield f"threshold {t}", bw
        yield f"threshold {t} inverted", ImageOps.invert(bw)
    for s in (2, 4):
        yield f"upscaled x{s}", g.resize((g.width * s, g.height * s), Image.NEAREST)
    for r in (90, 180, 270):
        yield f"rotated {r}", g.rotate(r, expand=True)
    yield "white border", ImageOps.expand(g, border=40, fill=255)
    yield "white border inverted", ImageOps.expand(ImageOps.invert(g), border=40, fill=255)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("images", nargs="+")
    a = ap.parse_args()
    for path in a.images:
        img = Image.open(path)
        for name, v in variants(img):
            res = decode(v)
            if res:
                for r in res:
                    print(f"{path}: [{name}] {r.type}: {r.data.decode(errors='replace')}")
                break
        else:
            print(f"{path}: nothing decoded (damaged? try repairing finder patterns, or a different symbology)")


if __name__ == "__main__":
    main()
