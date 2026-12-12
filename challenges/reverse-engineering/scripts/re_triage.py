#!/usr/bin/env python3
"""re_triage.py - first look at a reversing target without running it.

    python3 re_triage.py ./crackme
    python3 re_triage.py checker.pyc
    python3 re_triage.py app.exe --strings 40      # show more interesting strings

Reports: format/arch, stripped or not, packer signs (UPX marker, high entropy), interesting imports
(strcmp/memcmp/ptrace/...), interesting strings (password-like, base64, flag-like), and which type
guide to start with. Standard library only.
"""
import argparse
import math
import re
from collections import Counter
from pathlib import Path

G = "challenges/reverse-engineering/challenge-types/"
IMPORTS = {b"strcmp": "compares strings: break on its call, read rsi", b"strncmp": "same as strcmp",
           b"memcmp": "compares buffers: break on its call, read rsi", b"ptrace": "anti-debugging check likely",
           b"IsDebuggerPresent": "Windows anti-debugging", b"getenv": "behaviour depends on environment",
           b"time": "time-based behaviour / seeding", b"srand": "PRNG: predictable if the seed is known",
           b"fork": "child process (debug the child: `set follow-fork-mode child`)", b"signal": "signal handlers may hide logic",
           b"mprotect": "self-modifying / unpacking code", b"dlopen": "loads code at runtime"}


def entropy(b):
    if not b:
        return 0.0
    c = Counter(b)
    return -sum(v / len(b) * math.log2(v / len(b)) for v in c.values())


def strings(data, n=6):
    return [m.group().decode() for m in re.finditer(rb"[\x20-\x7e]{%d,}" % n, data)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--strings", type=int, default=15)
    a = ap.parse_args()
    p = Path(a.file)
    data = p.read_bytes()
    tips = []
    head = data[:4]
    if head == b"\x7fELF":
        bits = 64 if data[4] == 2 else 32
        arch = {0x3e: "x86-64", 0x03: "x86", 0xb7: "ARM64", 0x28: "ARM", 0xf3: "RISC-V"}.get(int.from_bytes(data[18:20], "little"), "other")
        stripped = b".symtab" not in data
        kind = f"ELF {bits}-bit {arch}, {'stripped' if stripped else 'not stripped (function names available)'}"
        if stripped:
            tips.append(f"stripped: find main via __libc_start_main's first argument; dynamic analysis -> {G}dynamic-analysis-gdb/")
    elif head[:2] == b"MZ":
        kind = "PE (Windows) executable"
        if b"mscoree.dll" in data or b"BSJB" in data:
            kind += " - .NET: decompile with dnSpy/ILSpy (source-level)"
    elif data[2:4] == b"\r\n" and len(data) > 16:
        kind = f"Python bytecode (.pyc), magic {data[:4].hex()}"
        tips.append(f"bytecode -> {G}python-bytecode/ (use the matching Python version)")
    elif head == b"PK\x03\x04":
        kind = "ZIP container (JAR/APK/…): unzip it; Java/Android -> jadx"
    elif head == b"\x00asm":
        kind = "WebAssembly: wasm2wat / wasm-decompile, or run in a browser and debug"
    else:
        kind = "unknown format (try `file`)"
    print(f"file:     {p}  ({len(data)} bytes)")
    print(f"format:   {kind}")
    ent = entropy(data)
    upx = b"UPX!" in data or b"UPX0" in data
    print(f"entropy:  {ent:.2f} bits/byte{'  (high: packed/compressed/encrypted?)' if ent > 7.2 else ''}")
    if upx:
        print("packer:   UPX markers found -> `upx -d` on a copy")
        tips.insert(0, f"packed -> {G}packed-binaries/")
    found = [(name.decode(), why) for name, why in IMPORTS.items() if re.search(rb"\x00" + name + rb"\x00", data)]
    for name, why in found:
        print(f"import:   {name:18} {why}")
        if name == "ptrace":
            tips.append(f"ptrace -> {G}anti-debugging/")
        if name in ("strcmp", "memcmp", "strncmp"):
            tips.append(f"comparison function -> {G}dynamic-analysis-gdb/ or {G}static-string-analysis/")
    ss = strings(data)
    interesting = [s for s in ss if re.search(r"flag|pass|key|secret|correct|wrong|nope|ctf|\{", s, re.I)]
    b64 = [s for s in ss if re.fullmatch(r"[A-Za-z0-9+/]{16,}={0,2}", s)]
    noise = ("crtstuff.c", "deregister_tm_clones", "register_tm_clones", "frame_dummy", "completed.0", "Correct!")
    pwlike = [s for s in ss if re.fullmatch(r"[A-Za-z0-9_!@#$%^&*-]{8,40}", s) and not s.startswith(("GLIBC", "_", "GCC"))
              and s not in noise and not re.search(r"\.(c|so|o)(\.\d+)?$", s)]
    print(f"strings:  {len(ss)} printable strings >= 6 chars")
    if ent > 7.2:
        print("  (packed/encrypted: strings are mostly noise until you unpack)")
        interesting, pwlike, b64 = [], [], []
    for title, lst in (("messages", interesting), ("password-like", pwlike), ("base64-like", b64)):
        if lst:
            print(f"  {title}: " + ", ".join(repr(s) for s in lst[:a.strings]))
    if not tips:
        tips.append(f"open in Ghidra; find the check function; then {G}static-string-analysis/, {G}xor-encoded-check/, "
                    f"{G}algorithm-reversing/ or {G}constraint-solving-z3/")
    print("next:     " + "\n          ".join(dict.fromkeys(tips)))


if __name__ == "__main__":
    main()
