#!/usr/bin/env python3
"""pyc_dump.py - inspect a Python .pyc without running it: version, constants, names, disassembly.

    python3 pyc_dump.py checker.pyc                # summary: version, functions, constants, strings
    python3 pyc_dump.py checker.pyc --dis          # full disassembly (all nested code objects)
    python3 pyc_dump.py checker.pyc --func check   # disassemble one function

The disassembly needs the SAME Python version that produced the file (the script tells you which
one). Decompilers (pycdc, decompyle3, uncompyle6) give source but often fail on new versions;
disassembly always works with the matching interpreter. Loading a .pyc does not execute it.
"""
import argparse
import dis
import importlib.util
import marshal
import sys
from pathlib import Path

# magic number (first 2 bytes, little-endian) -> Python version (approximate ranges)
MAGIC = [(3495, "3.11"), (3531, "3.12"), (3571, "3.13"), (3600, "3.14")]


def version_of(magic):
    n = int.from_bytes(magic[:2], "little")
    best = "older than 3.11"
    for m, v in MAGIC:
        if n >= m:
            best = v
    return n, best


def walk(code, depth=0):
    yield code, depth
    for c in code.co_consts:
        if hasattr(c, "co_code"):
            yield from walk(c, depth + 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pyc")
    ap.add_argument("--dis", action="store_true")
    ap.add_argument("--func")
    a = ap.parse_args()
    data = Path(a.pyc).read_bytes()
    n, ver = version_of(data[:4])
    mine = importlib.util.MAGIC_NUMBER
    print(f"magic {data[:4].hex()} (#{n}) -> Python {ver}; this interpreter: {sys.version.split()[0]} (magic {mine.hex()})")
    if data[:4] != mine:
        sys.exit("version mismatch: run this script with the matching Python (e.g. `uv run --python 3.X pyc_dump.py ...`)")
    code = marshal.loads(data[16:])
    for c, d in walk(code):
        consts = [x for x in c.co_consts if not hasattr(x, "co_code") and x is not None]
        print(f"{'  ' * d}code {c.co_name!r} (line {c.co_firstlineno}) names={list(c.co_names)[:12]}")
        if consts:
            print(f"{'  ' * d}  consts: {consts[:12]}")
    if a.func:
        target = next((c for c, _ in walk(code) if c.co_name == a.func), None)
        if not target:
            sys.exit(f"no function {a.func}")
        dis.dis(target)
    elif a.dis:
        dis.dis(code)


if __name__ == "__main__":
    main()
