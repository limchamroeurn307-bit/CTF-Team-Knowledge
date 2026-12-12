"""Compile each vulnerable program into public/NN/chall with the protections its type needs."""
import shutil
import subprocess
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"
NOCAN = ["-fno-stack-protector"]
NOPIE = ["-no-pie"]
LAZY = ["-Wl,-z,lazy,-z,relro"]               # partial RELRO, lazy binding
OPTS = {  # nn: (source, extra gcc flags)
    "01": ("01_ret2win.c", NOCAN + NOPIE),
    "02": ("02_variable_overwrite.c", NOCAN + NOPIE),
    "03": ("03_shellcode.c", NOCAN + NOPIE + ["-z", "execstack"]),
    "04": ("04_format_string.c", NOPIE),
    "05": ("05_ret2libc.c", NOCAN + NOPIE),
    "06": ("06_rop_chain.c", NOCAN + NOPIE + ["-static"]),
    "07": ("07_integer_overflow.c", NOCAN + NOPIE),
    "08": ("08_canary_bypass.c", ["-fstack-protector-all"] + NOPIE),
    "09": ("09_use_after_free.c", NOCAN + NOPIE),
    "10": ("10_double_free.c", NOCAN + NOPIE),
    "11": ("11_tcache_poisoning.c", NOCAN + NOPIE),
    "12": ("12_heap_overflow.c", NOCAN + NOPIE),
    "13": ("13_pie_leak.c", NOCAN),                              # PIE on (gcc default)
    "14": ("14_partial_overwrite.c", NOCAN),                     # PIE on
    "15": ("15_got_overwrite.c", NOPIE + LAZY),                  # partial RELRO: GOT writable
    "16": ("16_stack_pivot.c", NOCAN + NOPIE),
    "17": ("17_off_by_one.c", []),                               # all defaults (canary, PIE, full RELRO)
    "18": ("18_seccomp_orw.c", []),
    "19": ("19_srop.c", NOCAN + NOPIE),
    "20": ("20_ret2dlresolve.c", NOCAN + NOPIE + LAZY),
    "21": ("21_toctou_race.c", []),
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
