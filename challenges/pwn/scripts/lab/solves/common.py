"""Helpers for PWN lab exploits. Each exploit runs public/NN/chall locally with pwntools."""
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB.parents[2] / "shared" / "scripts"))
from labkit import step, show, find_flag, done  # noqa: E402,F401
from pwn import context, ELF, process  # noqa: E402

context.log_level = "error"
context.arch = "amd64"


def chall(nn):
    """Return (ELF, path, cwd) for public/NN/chall."""
    d = LAB / "public" / nn
    return ELF(str(d / "chall"), checksec=False), str(d / "chall"), str(d)


def start(nn):
    elf, path, cwd = chall(nn)
    return elf, process(path, cwd=cwd)


def protections(elf):
    return (f"arch={elf.arch} RELRO={elf.relro} canary={elf.canary} NX={elf.nx} PIE={elf.pie}"
            + (" static" if elf.statically_linked else ""))


def buffer_offset(path, func="vuln"):
    """Distance from the start of the input buffer to the saved return address, read from the
    disassembly: the buffer address is loaded as `lea rax,[rbp-X]` before the input call, and the
    return address sits at rbp+8, so offset = X + 8."""
    import re
    import subprocess
    asm = subprocess.run(["objdump", "-d", "-M", "intel", "--no-show-raw-insn", path], capture_output=True, text=True).stdout
    body = asm.split(f"<{func}>:")[1].split("\n\n")[0]
    lines = body.splitlines()
    for i, ln in enumerate(lines):
        if re.search(r"call .*<(gets|read|__libc_read|fgets|_IO_gets)", ln):
            for prev in reversed(lines[:i]):
                m = re.search(r"lea +r[ds]?[ai]?[xi],\[rbp-(0x[0-9a-f]+)\]", prev)
                if m:
                    print(f"    disassembly: {prev.strip()}  ->  buffer at rbp-{m.group(1)}")
                    return int(m.group(1), 16) + 8
    raise ValueError("input call not found")
