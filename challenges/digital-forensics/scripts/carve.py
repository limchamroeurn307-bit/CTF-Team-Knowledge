#!/usr/bin/env python3
"""carve.py - find files embedded inside another file by their signatures, and optionally extract them.

    python3 carve.py blob.bin                 # list embedded signatures with offsets
    python3 carve.py cat.jpg -x carved/       # extract each hit from its offset to the next hit/end

A small, dependency-free stand-in for `binwalk -e` / `foremost`. Extraction cuts from each
signature to the next one (or end of file): containers like ZIP still open fine with `unzip`,
other formats may carry trailing bytes. Signatures inside compressed data are not seen.
"""
import argparse
from pathlib import Path

SIGS = [(b"PK\x03\x04", "zip", "ZIP local file header"), (b"\x89PNG\r\n\x1a\n", "png", "PNG image"),
        (b"\xff\xd8\xff", "jpg", "JPEG image"), (b"GIF87a", "gif", "GIF image"), (b"GIF89a", "gif", "GIF image"),
        (b"%PDF-", "pdf", "PDF document"), (b"7z\xbc\xaf\x27\x1c", "7z", "7-Zip archive"), (b"Rar!\x1a\x07", "rar", "RAR archive"),
        (b"\x1f\x8b\x08", "gz", "gzip data"), (b"BZh", "bz2", "bzip2 data"), (b"\xfd7zXZ\x00", "xz", "xz data"),
        (b"\x7fELF", "elf", "ELF executable"), (b"MZ", "exe", "DOS/PE executable"), (b"SQLite format 3\x00", "sqlite", "SQLite database"),
        (b"RIFF", "riff", "RIFF (WAV/AVI)"), (b"ID3", "mp3", "MP3 with ID3"), (b"OggS", "ogg", "Ogg"), (b"ustar", "tar", "tar (at +257)")]


def scan(data):
    hits = []
    for sig, ext, desc in SIGS:
        start = 0
        while (pos := data.find(sig, start)) != -1:
            real = pos - 257 if ext == "tar" else pos
            if ext not in ("exe", "bz2") or pos == 0 or data[pos:pos + 2] == b"MZ" and data[pos + 0x3c:pos + 0x40]:
                hits.append((real, ext, desc))
            start = pos + 1
    hits = sorted(set(h for h in hits if h[0] >= 0))
    # MZ and BZh match by chance in random data; keep them only at offset 0 or when clearly structured
    return [h for h in hits if h[1] not in ("exe", "bz2") or h[0] == 0]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("-x", "--extract", help="output folder")
    a = ap.parse_args()
    data = Path(a.file).read_bytes()
    hits = scan(data)
    print(f"{a.file}: {len(data)} bytes, {len(hits)} signature(s)")
    for off, ext, desc in hits:
        print(f"  {off:>10}  0x{off:08x}  {desc}")
    if a.extract:
        out = Path(a.extract)
        out.mkdir(parents=True, exist_ok=True)
        for i, (off, ext, _) in enumerate(hits):
            end = next((h[0] for h in hits[i + 1:] if h[0] > off), len(data))
            dst = out / f"{off:08x}.{ext}"
            dst.write_bytes(data[off:end])
            print(f"  wrote {dst} ({end - off} bytes)")


if __name__ == "__main__":
    main()
