#!/usr/bin/env python3
"""stego_check.py - quick checks for data hidden in an image (PNG/JPEG/BMP/GIF).

    python3 stego_check.py image.png
    python3 stego_check.py photo.jpg --lsb-bytes 200 --save-planes out/   # also write bit-plane images

Checks, in order: real type vs extension; data appended after the end marker; metadata text
(EXIF, PNG tEXt/zTXt/iTXt chunks, JPEG comments); least-significant-bit text in R, G, B, A and
RGB interleaved (MSB-first and LSB-first); and prints any FLAG{...} it finds.
Needs Pillow (`pip install pillow`). Does not crack password-protected stego (steghide/outguess):
for JPEGs with nothing found, try `steghide extract -sf photo.jpg` with an empty/guessed password.
"""
import argparse
import re
import struct
import zlib
from pathlib import Path

from PIL import Image

FLAG = re.compile(rb"[A-Za-z0-9_]{2,10}\{[^}\s]{3,80}\}")
SIGS = {b"\x89PNG\r\n\x1a\n": "PNG", b"\xff\xd8\xff": "JPEG", b"GIF8": "GIF", b"BM": "BMP"}
EMBED = {b"PK\x03\x04": "ZIP", b"\x89PNG": "PNG", b"\xff\xd8\xff": "JPEG", b"%PDF": "PDF", b"7z\xbc\xaf": "7z",
         b"Rar!": "RAR", b"\x1f\x8b\x08": "gzip"}


def report_flags(label, data):
    for m in FLAG.finditer(data):
        print(f"  !! flag-like in {label}: {m.group(0).decode(errors='replace')}")


def png_chunks(data):
    pos, out = 8, []
    while pos + 8 <= len(data):
        length, ctype = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + length]
        out.append((ctype.decode(errors="replace"), body, pos))
        pos += 12 + length
        if ctype == b"IEND":
            return out, pos
    return out, pos


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image")
    ap.add_argument("--lsb-bytes", type=int, default=120, help="bytes to decode per LSB variant")
    ap.add_argument("--save-planes", help="folder for bit-plane images (bit 0 of each channel)")
    a = ap.parse_args()
    p = Path(a.image)
    data = p.read_bytes()
    kind = next((v for k, v in SIGS.items() if data.startswith(k)), "unknown")
    exts = {"PNG": {".png"}, "JPEG": {".jpg", ".jpeg", ".jfif"}, "GIF": {".gif"}, "BMP": {".bmp"}}.get(kind, set())
    print(f"[type] {kind} (extension {p.suffix or 'none'}){'  <- mismatch!' if p.suffix.lower() not in exts else ''}")

    print("[appended data]")
    end = None
    if kind == "PNG":
        chunks, end = png_chunks(data)
        for ctype, body, pos in chunks:
            if ctype in ("tEXt", "iTXt", "zTXt"):
                text = zlib.decompress(body.split(b"\x00", 2)[-1][1:]) if ctype == "zTXt" else body
                print(f"  {ctype} chunk: {text[:200]!r}")
                report_flags(ctype, text)
            elif ctype not in ("IHDR", "IDAT", "IEND", "PLTE", "sRGB", "gAMA", "pHYs", "cHRM", "bKGD", "tIME"):
                print(f"  unusual chunk {ctype} ({len(body)} bytes) at {pos}")
    elif kind == "JPEG":
        end = data.rfind(b"\xff\xd9") + 2
        for m in re.finditer(rb"\xff\xfe(..)", data):
            ln = struct.unpack(">H", m.group(1))[0]
            print(f"  JPEG comment: {data[m.end():m.end() + ln - 2][:200]!r}")
    if end and end < len(data):
        tail = data[end:]
        what = next((v for k, v in EMBED.items() if tail.startswith(k)), "unknown data")
        print(f"  {len(tail)} bytes after the end marker (offset {end}): {what}  -> carve.py / unzip / dd")
        report_flags("appended data", tail)
    else:
        print("  none")

    print("[metadata]")
    img = Image.open(p)
    exif = img.getexif()
    items = dict(exif)
    try:
        items.update(exif.get_ifd(0x8769))
    except Exception:
        pass
    from PIL.ExifTags import TAGS
    for k, v in items.items():
        if isinstance(v, (str, bytes)) and len(v) > 2:
            print(f"  EXIF {TAGS.get(k, hex(k))}: {v[:120]!r}")
            report_flags("EXIF", v if isinstance(v, bytes) else v.encode())
    for k, v in (img.info or {}).items():
        if isinstance(v, (str, bytes)) and k not in ("exif", "icc_profile"):
            print(f"  info {k}: {v[:120]!r}")
    print("  (run `exiftool -a -G1` for the complete list, incl. XMP and GPS)")

    print("[LSB]")
    rgba = img.convert("RGBA")
    px = list(rgba.get_flattened_data() if hasattr(rgba, "get_flattened_data") else rgba.getdata())
    n = a.lsb_bytes * 8
    variants = {"R": [q[0] & 1 for q in px[:n]], "G": [q[1] & 1 for q in px[:n]], "B": [q[2] & 1 for q in px[:n]],
                "A": [q[3] & 1 for q in px[:n]], "RGB": [c & 1 for q in px[:n] for c in q[:3]][:n]}
    for name, bits in variants.items():
        for order in ("msb", "lsb"):
            by = bytes(int("".join(map(str, bits[i:i + 8] if order == "msb" else bits[i:i + 8][::-1])), 2)
                       for i in range(0, len(bits) - 7, 8))
            score = sum(32 <= b < 127 for b in by[:48])
            if score > 30:
                print(f"  {name:3} {order}-first: {by[:60]!r}")
            report_flags(f"LSB {name} {order}-first", by)
    print("  (only variants that look like text are shown)")
    if a.save_planes:
        out = Path(a.save_planes)
        out.mkdir(parents=True, exist_ok=True)
        for i, ch in enumerate("RGB"):
            plane = Image.new("1", rgba.size)
            plane.putdata([q[i] & 1 for q in px])
            plane.save(out / f"{p.stem}_{ch}0.png")
        print(f"  bit-plane images written to {out}/")


if __name__ == "__main__":
    main()
