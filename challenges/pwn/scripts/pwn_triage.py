#!/usr/bin/env python3
"""pwn_triage.py - first look at a PWN binary: protections, dangerous calls, useful symbols, likely type.

    python3 pwn_triage.py ./chall
    python3 pwn_triage.py ./chall --libc ./libc.so.6     # also show libc offsets used by ret2libc

Reads the file only (never runs it). Needs pwntools (`pip install pwntools`).
Output: checksec line, imported dangerous functions, win/flag/shell symbols, "/bin/sh" strings,
available simple gadgets, and a suggested first technique with a link to the type guide.
"""
import argparse
import re
import sys

try:
    from pwn import ELF, ROP, context
except ImportError:
    sys.exit("pwntools missing: pip install pwntools")

DANGER = {"gets": "unbounded read -> stack overflow", "strcpy": "no length check", "strcat": "no length check",
          "sprintf": "no length check", "scanf": "check %s without width", "__isoc99_scanf": "check %s without width",
          "read": "compare size with buffer", "fgets": "compare size with buffer", "memcpy": "length from input?",
          "printf": "format string if the format is user input", "system": "ret2plt / command call available",
          "execve": "direct shell possible", "mprotect": "make memory executable (ROP)", "free": "heap: UAF/double free?",
          "malloc": "heap challenge"}
GUIDES = "challenges/pwn/challenge-types/"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("binary")
    ap.add_argument("--libc")
    a = ap.parse_args()
    context.log_level = "error"
    elf = ELF(a.binary, checksec=False)
    print(f"file:  {a.binary}  arch={elf.arch} bits={elf.bits} {'static' if elf.statically_linked else 'dynamic'}")
    print(f"prot:  RELRO={elf.relro or 'No'}  canary={elf.canary}  NX={elf.nx}  PIE={elf.pie}"
          + ("  (canary/NX may be over-reported for static binaries: check the function itself)" if elf.statically_linked else ""))
    names = set(elf.plt)
    hits = [(f, why) for f, why in DANGER.items() if f in names]
    if elf.statically_linked:
        print("calls: static binary: all of libc is inside, so imports say nothing; read main()/vuln() in a decompiler")
    else:
        print("calls: " + (", ".join(f"{f} ({w})" for f, w in hits) if hits else "none of the usual suspects"))
    keys = ("win", "flag", "shell", "backdoor", "secret")
    wins = sorted((s for s in elf.symbols if re.search(r"(^|_)(win|flag|shell|backdoor|secret)", s.lower()) and not s.startswith(("_", "."))
                   and not s.endswith((".c", ".o")) and "@" not in s and elf.symbols[s]),
                  key=lambda s: next(i for i, k in enumerate(keys) if k in s.lower()))
    print("syms:  " + (", ".join(f"{s}@{hex(elf.symbols[s])}" for s in wins[:10]) if wins else "no win/flag/shell symbols"))
    binsh = list(elf.search(b"/bin/sh\x00"))
    print(f"str:   '/bin/sh' {'at ' + hex(binsh[0]) if binsh else 'not in binary'}")
    rop = ROP(elf)
    gad = {g: rop.find_gadget(g.split("; ")) for g in ("pop rdi; ret", "pop rsi; ret", "pop rdx; ret", "pop rax; ret", "ret", "syscall")}
    print("gadg:  " + ", ".join(f"{g}={'yes' if v else 'no'}" for g, v in gad.items()))
    if a.libc:
        libc = ELF(a.libc, checksec=False)
        print(f"libc:  puts={hex(libc.symbols['puts'])} system={hex(libc.symbols['system'])} "
              f"/bin/sh={hex(next(libc.search(b'/bin/sh')))}")
    tips = []
    if "printf" in names:
        tips.append(f"if your input reaches printf, send `%p.%p.%p`: hex values = format string -> {GUIDES}format-string/")
    if wins and not elf.canary:
        tips.append(f"overflow + return to {wins[0]} -> {GUIDES}ret2win/")
    if elf.canary and not elf.statically_linked:
        tips.append(f"canary: leak it first (format string / byte brute force) -> {GUIDES}stack-canary-bypass/")
    if not elf.nx:
        tips.append(f"NX off: shellcode on the stack -> {GUIDES}shellcode-injection/")
    if elf.statically_linked:
        tips.append(f"static: gadgets galore -> ROP to execve / SROP -> {GUIDES}rop-chains/")
    elif elf.nx and not wins:
        tips.append(f"no win(): leak libc, then ret2libc -> {GUIDES}ret2libc/")
    print("next:  " + ("\n       ".join(tips) if tips else "read main() in a decompiler; look for the input path"))


if __name__ == "__main__":
    main()
