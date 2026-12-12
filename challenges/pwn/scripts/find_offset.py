#!/usr/bin/env python3
"""find_offset.py - distance from an input buffer to the saved return address (x86-64 ELF).

    python3 find_offset.py ./chall                     # static: read `lea reg,[rbp-X]` before the input call in vuln()
    python3 find_offset.py ./chall --func main
    python3 find_offset.py ./chall --cyclic            # dynamic: send a cyclic pattern, read the crash from the core file
    python3 find_offset.py ./chall --cyclic --prefix '1\\n' --length 400   # send something first (menu choice)

Static mode never runs the binary. Dynamic mode runs it locally: only use it on challenge
binaries you are allowed to run (preferably in a VM) and needs core dumps enabled (`ulimit -c unlimited`).
Static mode assumes a frame pointer (rbp); if it disagrees with --cyclic, trust --cyclic.
"""
import argparse
import re
import subprocess
import sys


def static(path, func):
    asm = subprocess.run(["objdump", "-d", "-M", "intel", "--no-show-raw-insn", path], capture_output=True, text=True).stdout
    if f"<{func}>:" not in asm:
        sys.exit(f"function {func} not found (stripped binary? use --cyclic)")
    lines = asm.split(f"<{func}>:")[1].split("\n\n")[0].splitlines()
    found = False
    for i, ln in enumerate(lines):
        m = re.search(r"call .*<((?:__isoc99_|_IO_|__libc_)?(?:gets|read|fgets|scanf|strcpy|memcpy|recv)\w*)", ln)
        if not m:
            continue
        for prev in reversed(lines[max(0, i - 8):i]):
            lm = re.search(r"lea +\w+,\[rbp-(0x[0-9a-f]+)\]", prev)
            if lm:
                x = int(lm.group(1), 16)
                print(f"{m.group(1):12} buffer at rbp-{lm.group(1)} ({prev.strip()})")
                print(f"  offset to saved rbp: {x}   offset to return address: {x + 8}")
                found = True
                break
    if not found:
        print("no `lea reg,[rbp-X]` before an input call: try --cyclic")


def dynamic(path, length, prefix):
    from pwn import context, cyclic, cyclic_find, process
    context.log_level = "error"
    p = process(path)
    if prefix:
        p.send(prefix.encode().decode("unicode_escape").encode("latin-1"))
    p.sendline(cyclic(length))
    p.wait(timeout=5)
    core = p.corefile
    if core is None:
        sys.exit("no core file: run `ulimit -c unlimited` first")
    top = core.read(core.rsp, 8)
    off = cyclic_find(top[:4])
    print(f"crash: rip={hex(core.rip)} fault={hex(core.fault_addr)}; bytes at rsp={top!r}")
    print(f"offset to return address: {off}" if off >= 0 else "pattern not at rsp: the crash was not a plain ret overwrite")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("binary")
    ap.add_argument("--func", default="vuln")
    ap.add_argument("--cyclic", action="store_true")
    ap.add_argument("--length", type=int, default=300)
    ap.add_argument("--prefix", default="")
    a = ap.parse_args()
    dynamic(a.binary, a.length, a.prefix) if a.cyclic else static(a.binary, a.func)


if __name__ == "__main__":
    main()
