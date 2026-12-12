"""Compile each vulnerable program into public/NN/chall with the protections its type needs."""
import shutil
import subprocess
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"
NOCAN = ["-fno-stack-protector"]
NOPIE = ["-no-pie"]
OPTS = {  # nn: (source, extra gcc flags)
    "01": ("01_ret2win.c", NOCAN + NOPIE),
    "02": ("02_variable_overwrite.c", NOCAN + NOPIE),
    "03": ("03_shellcode.c", NOCAN + NOPIE + ["-z", "execstack"]),
    "04": ("04_format_string.c", NOPIE),
    "05": ("05_ret2libc.c", NOCAN + NOPIE),
    "06": ("06_rop_chain.c", NOCAN + NOPIE + ["-static"]),
    "07": ("07_integer_overflow.c", NOCAN + NOPIE),
    "08": ("08_canary_bypass.c", ["-fstack-protector-all"] + NOPIE),
}


def make(nn):
    def gen(flag, out: Path):
        src, extra = OPTS[nn]
        shutil.copy(SRC / src, out / src)
        shutil.copy(SRC / "common.h", out / "common.h")
        subprocess.run(["gcc", "-O0", "-g", "-w", "-o", str(out / "chall"), str(SRC / src), *extra], check=True, capture_output=True)
        (out / "flag.txt").write_text(flag + "\n")
    return gen


GENERATORS = {nn: make(nn) for nn in OPTS}
