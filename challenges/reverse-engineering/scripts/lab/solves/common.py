"""Helpers for RE lab solves: the crackmes in public/NN/ are analysed and (in a sandbox) run."""
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB.parents[2] / "shared" / "scripts"))
from labkit import step, show, find_flag, done  # noqa: E402,F401


def pub(nn, name="crackme"):
    return LAB / "public" / nn / name


def run(path, stdin_text, timeout=10):
    """Run a lab crackme with the given input (only ever do this with files you trust or inside a VM)."""
    p = subprocess.run([str(path)], input=stdin_text.encode(), capture_output=True, timeout=timeout, cwd=Path(path).parent)
    return (p.stdout + p.stderr).decode(errors="replace")


def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout


PIE_BASE = 0x555555554000   # where gdb loads a PIE binary (gdb disables ASLR by default)


def gdb_arg_at_call(path, func, stdin_text, reg="rsi"):
    """Break on the program's own `call <func@plt>` (not on libc's symbol, which the loader also hits)
    and print the string in `reg` (2nd argument = rsi)."""
    import re
    asm = sh(f"objdump -d -M intel --no-show-raw-insn {path}")
    m = re.search(rf"^ *([0-9a-f]+):\s+call +[0-9a-f]+ <{func}@plt>", asm, re.M)
    off = int(m.group(1), 16)
    bp = PIE_BASE + off if off < 0x400000 else off
    print(f"    call {func}@plt at offset {hex(off)} -> breakpoint *{hex(bp)}")
    cmd = (f"cd {Path(path).parent} && printf '%s\\n' '{stdin_text}' | gdb -q -batch -ex 'break *{hex(bp)}' -ex run "
           f"-ex 'x/s ${reg}' {path} 2>&1")
    return sh(cmd)
