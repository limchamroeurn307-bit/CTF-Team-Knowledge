#!/usr/bin/env python3
"""file_triage.py - first look at any challenge file, without executing it.

Reports: size, hashes, magic-byte type (built-in table, works without `file`),
extension mismatch, entropy (packed/encrypted/compressed?), embedded signatures at
non-zero offsets (appended/hidden files), printable-string stats, flag-like strings,
and a suggested next step per type.

Usage
    python3 file_triage.py chall.bin
    python3 file_triage.py *.png --json
    python3 file_triage.py dir/ -r          # every file under dir

Never executes or extracts anything. Safe on hostile files.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

# (magic bytes, offset, label, typical extensions, next step)
SIGNATURES = [
    (b"\x7fELF", 0, "ELF executable", {".elf", "", ".so", ".o"}, "rev/pwn: checksec, file, strings, Ghidra"),
    (b"MZ", 0, "Windows PE/DOS executable", {".exe", ".dll", ".sys"}, "rev: pe_triage, Ghidra/IDA, detect packer (DIE)"),
    (b"\xca\xfe\xba\xbe", 0, "Java class or Mach-O fat", {".class"}, "rev: javap -c / jadx / CFR"),
    (b"\xcf\xfa\xed\xfe", 0, "Mach-O 64-bit", {""}, "rev: Ghidra"),
    (b"PK\x03\x04", 0, "ZIP container (zip/jar/apk/docx/xlsx/odt)", {".zip", ".jar", ".apk", ".docx", ".xlsx", ".pptx", ".odt"}, "unzip -l; check for encryption, comments, extra files"),
    (b"Rar!\x1a\x07", 0, "RAR archive", {".rar"}, "unrar l; 7z l"),
    (b"7z\xbc\xaf\x27\x1c", 0, "7-Zip archive", {".7z"}, "7z l"),
    (b"\x1f\x8b", 0, "gzip", {".gz", ".tgz"}, "gunzip -c | file -"),
    (b"BZh", 0, "bzip2", {".bz2"}, "bunzip2"),
    (b"\xfd7zXZ\x00", 0, "xz", {".xz"}, "unxz"),
    (b"\x28\xb5\x2f\xfd", 0, "zstd", {".zst"}, "zstd -d"),
    (b"ustar", 257, "tar archive", {".tar"}, "tar tvf"),
    (b"\x89PNG\r\n\x1a\n", 0, "PNG image", {".png"}, "forensics: pngcheck, zsteg, exiftool, check data after IEND"),
    (b"\xff\xd8\xff", 0, "JPEG image", {".jpg", ".jpeg"}, "forensics: exiftool, steghide, data after FFD9"),
    (b"GIF87a", 0, "GIF image", {".gif"}, "frames: convert x.gif frame_%d.png"),
    (b"GIF89a", 0, "GIF image", {".gif"}, "frames: convert x.gif frame_%d.png"),
    (b"BM", 0, "BMP image", {".bmp"}, "LSB stego is common in BMP"),
    (b"RIFF", 0, "RIFF container (WAV/AVI/WEBP)", {".wav", ".avi", ".webp"}, "audio: Audacity spectrogram, sonic-visualiser"),
    (b"ID3", 0, "MP3 with ID3 tag", {".mp3"}, "exiftool; spectrogram"),
    (b"fLaC", 0, "FLAC audio", {".flac"}, "spectrogram"),
    (b"OggS", 0, "Ogg container", {".ogg", ".opus"}, "spectrogram"),
    (b"\x00\x00\x00\x18ftyp", 0, "MP4/MOV (ftyp)", {".mp4", ".mov", ".m4a"}, "ffprobe; extract frames"),
    (b"\x00\x00\x00\x20ftyp", 0, "MP4/MOV (ftyp)", {".mp4", ".mov", ".m4a"}, "ffprobe; extract frames"),
    (b"%PDF", 0, "PDF document", {".pdf"}, "pdfinfo, pdfimages, qpdf --qdf, peepdf; look for JS/embedded files"),
    (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1", 0, "OLE2 (old Office .doc/.xls, .msg)", {".doc", ".xls", ".ppt", ".msg"}, "olevba, oledump"),
    (b"SQLite format 3\x00", 0, "SQLite database", {".db", ".sqlite", ".sqlite3"}, "sqlite3 .tables; check freelist/WAL"),
    (b"\xd4\xc3\xb2\xa1", 0, "PCAP (little-endian)", {".pcap"}, "tshark -qz io,phs; Wireshark"),
    (b"\xa1\xb2\xc3\xd4", 0, "PCAP (big-endian)", {".pcap"}, "tshark -qz io,phs"),
    (b"\x0a\x0d\x0d\x0a", 0, "PCAPNG", {".pcapng"}, "tshark -qz io,phs"),
    (b"regf", 0, "Windows registry hive", {"", ".dat", ".hive"}, "regripper / python-registry"),
    (b"ElfFile\x00", 0, "Windows EVTX event log", {".evtx"}, "python-evtx / chainsaw"),
    (b"\x00asm", 0, "WebAssembly module", {".wasm"}, "wasm2wat / wasm-decompile / ghidra-wasm"),
    (b"dex\n", 0, "Android DEX", {".dex"}, "jadx"),
    (b"-----BEGIN", 0, "PEM (key/cert)", {".pem", ".key", ".crt"}, "openssl x509/rsa -text -noout"),
    (b"\x42\x5a\x68", 0, "bzip2", {".bz2"}, "bunzip2"),
    (b"MSCF", 0, "Microsoft CAB", {".cab"}, "cabextract"),
    (b"\x4c\x00\x00\x00\x01\x14\x02\x00", 0, "Windows shortcut (LNK)", {".lnk"}, "lnkparse"),
    (b"#!", 0, "script with shebang", {".sh", ".py", ""}, "read it (do not run)"),
    (b"\xef\xbb\xbf", 0, "UTF-8 text with BOM", {".txt", ".csv"}, "text"),
    (b"\xff\xfe", 0, "UTF-16 LE text (BOM)", {".txt"}, "iconv -f utf-16"),
]
EMBED_SIGS = [(m, l) for m, off, l, _, _ in SIGNATURES
              if off == 0 and len(m) >= 4 and l not in ("script with shebang",)]
FLAG_RE = re.compile(rb"[A-Za-z0-9_]{2,12}\{[ -z|~]{3,120}\}")


def entropy(data: bytes) -> float:
    if not data:
        return 0.0
    c = Counter(data)
    n = len(data)
    return -sum(v / n * math.log2(v / n) for v in c.values())


def identify(data: bytes):
    for magic, off, label, exts, nxt in SIGNATURES:
        if data[off:off + len(magic)] == magic:
            return label, exts, nxt
    try:
        data[:4096].decode("utf-8")
        return "text (UTF-8/ASCII)", {".txt", ".md", ".csv", ".py", ".js", ".html", ""}, "read it; encoding_detector.py if it looks encoded"
    except UnicodeDecodeError:
        return "unknown binary", set(), "xxd | head; entropy; try binwalk"


def embedded(data: bytes, limit: int = 20):
    hits = []
    for magic, label in EMBED_SIGS:
        start = 1
        while len(hits) < limit:
            i = data.find(magic, start)
            if i < 0:
                break
            hits.append((i, label))
            start = i + 1
    return sorted(hits)


def triage(path: Path) -> dict:
    data = path.read_bytes()
    label, exts, nxt = identify(data)
    ent = entropy(data)
    printable = sum(32 <= b < 127 or b in (9, 10, 13) for b in data)
    rep = {
        "file": str(path), "size": len(data),
        "md5": hashlib.md5(data).hexdigest(), "sha256": hashlib.sha256(data).hexdigest(),
        "type": label, "extension": path.suffix.lower(),
        "extension_mismatch": bool(exts) and path.suffix.lower() not in exts,
        "entropy": round(ent, 3),
        "entropy_hint": ("very high: encrypted/compressed/packed" if ent > 7.5 else
                         "high: compressed media or mixed" if ent > 6.5 else
                         "medium: code/binary" if ent > 4.5 else "low: text or sparse data"),
        "printable_ratio": round(printable / max(1, len(data)), 3),
        "embedded_signatures": [{"offset": o, "hex_offset": hex(o), "type": l} for o, l in embedded(data)],
        "flags": sorted({m.decode(errors="replace") for m in FLAG_RE.findall(data)})[:20],
        "next_step": nxt,
    }
    if label == "PNG image":
        iend = data.rfind(b"IEND")
        if iend != -1 and iend + 8 < len(data):
            rep["trailing_data"] = f"{len(data) - iend - 8} bytes after IEND chunk"
    if label == "JPEG image":
        eoi = data.rfind(b"\xff\xd9")
        if eoi != -1 and eoi + 2 < len(data):
            rep["trailing_data"] = f"{len(data) - eoi - 2} bytes after FFD9 (end of image)"
    if label.startswith("ZIP"):
        rep["zip_encrypted_entries"] = bool(data[6] & 1) if len(data) > 7 else None
    return rep


def print_report(r: dict) -> None:
    print(f"== {r['file']}")
    print(f"   type     : {r['type']}" + ("   <-- EXTENSION MISMATCH" if r["extension_mismatch"] else ""))
    print(f"   size     : {r['size']} bytes   entropy {r['entropy']} ({r['entropy_hint']})")
    print(f"   sha256   : {r['sha256']}")
    print(f"   printable: {r['printable_ratio'] * 100:.1f}%")
    if r.get("trailing_data"):
        print(f"   TRAILING : {r['trailing_data']}")
    if r.get("zip_encrypted_entries"):
        print("   ZIP      : first entry is encrypted (try john/zip2john, bkcrack for known plaintext)")
    if r["embedded_signatures"]:
        print("   embedded signatures (possible hidden files):")
        for e in r["embedded_signatures"][:10]:
            print(f"     {e['hex_offset']:>10}  {e['type']}")
    for f in r["flags"]:
        print(f"   FLAG?    : {f}")
    print(f"   next     : {r['next_step']}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("-r", "--recursive", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    files = []
    for p in map(Path, a.paths):
        if p.is_dir():
            if not a.recursive:
                print(f"skip directory {p} (use -r)", file=sys.stderr)
                continue
            files += [f for f in p.rglob("*") if f.is_file()]
        elif p.is_file():
            files.append(p)
        else:
            print(f"not found: {p}", file=sys.stderr)
    if not files:
        return 1
    reports = []
    for f in files:
        try:
            reports.append(triage(f))
        except OSError as e:
            print(f"cannot read {f}: {e}", file=sys.stderr)
    if a.json:
        print(json.dumps(reports, indent=2))
    else:
        for r in reports:
            print_report(r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
