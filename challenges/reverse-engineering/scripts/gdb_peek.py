#!/usr/bin/env python3
"""gdb_peek.py - run a binary under gdb, stop at the program's own call to a function, print its arguments.

    python3 gdb_peek.py ./crackme --call strcmp --input AAAA
    python3 gdb_peek.py ./crackme --call memcmp --input "$(python3 -c 'print("A"*32)')"
    python3 gdb_peek.py ./crackme --call strcmp --input AAAA --hex 64      # also dump 64 bytes at rdi/rsi

Why the call site: `break strcmp` / `break memcmp` also stops inside the dynamic loader before main.
Breaking on `call <func@plt>` in the program only stops where the program compares your input.
PIE binaries are handled with gdb's fixed base 0x555555554000 (gdb disables ASLR).
RUNS THE BINARY: use only on files you trust or inside a VM. Needs gdb and objdump.
"""
import argparse
import re
import shlex
import subprocess
import sys
from pathlib import Path

PIE_BASE = 0x555555554000


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("binary")
    ap.add_argument("--call", required=True, help="function whose call site to stop at (strcmp, memcmp, strncmp, ...)")
    ap.add_argument("--input", default="AAAA", help="line sent on stdin")
    ap.add_argument("--hex", type=int, default=0, help="also dump N bytes at rdi and rsi")
    ap.add_argument("--nth", type=int, default=1, help="use the N-th call site (default 1)")
    a = ap.parse_args()
    path = str(Path(a.binary).resolve())
    asm = subprocess.run(["objdump", "-d", "-M", "intel", "--no-show-raw-insn", path], capture_output=True, text=True).stdout
    sites = re.findall(rf"^ *([0-9a-f]+):\s+call +[0-9a-f]+ <{re.escape(a.call)}(?:@plt)?>", asm, re.M)
    if len(sites) < a.nth:
        sys.exit(f"no call to {a.call} found (statically linked? try the libc symbol name, e.g. __strcmp_avx2)")
    off = int(sites[a.nth - 1], 16)
    pie = subprocess.run(["readelf", "-h", path], capture_output=True, text=True).stdout
    bp = PIE_BASE + off if "DYN" in pie else off
    print(f"{len(sites)} call(s) to {a.call}; breaking at #{a.nth}: offset {hex(off)} -> *{hex(bp)}")
    ex = ["-ex", f"break *{hex(bp)}", "-ex", "run", "-ex", "info registers rdi rsi rdx", "-ex", "x/s $rdi", "-ex", "x/s $rsi"]
    if a.hex:
        ex += ["-ex", f"x/{a.hex}xb $rdi", "-ex", f"x/{a.hex}xb $rsi"]
    cmd = f"printf '%s\\n' {shlex.quote(a.input)} | gdb -q -batch {' '.join(shlex.quote(x) for x in ex)} {shlex.quote(path)} 2>&1"
    out = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=Path(path).parent).stdout
    keep = [l for l in out.splitlines() if re.match(r"(rdi|rsi|rdx)\s|0x[0-9a-f]+[: <]", l)]
    print("\n".join(keep) if keep else out[-1500:])


if __name__ == "__main__":
    main()
