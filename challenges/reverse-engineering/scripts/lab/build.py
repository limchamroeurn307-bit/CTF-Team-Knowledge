"""Generate each crackme from a template in src/ (the flag is only stored encoded) and compile it into public/NN/."""
import py_compile
import random
import shutil
import subprocess
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"


def c_bytes(b):
    return ", ".join(f"0x{x:02x}" for x in b)


def gcc(c_file, out, *extra):
    subprocess.run(["gcc", "-O0", "-w", "-o", str(out), str(c_file), *extra], check=True, capture_output=True)


def render(name, out, **kw):
    text = (SRC / name).read_text()
    for k, v in kw.items():
        text = text.replace("@" + k + "@", str(v))
    (out / name).write_text(text)
    return out / name


def g01(flag, out):
    key = 0x2f
    c = render("01_password.c", out, PASSWORD="hunter2_is_not_secure", ENC=c_bytes(bytes(ch ^ key for ch in flag.encode())),
               N=len(flag), KEY=hex(key))
    gcc(c, out / "crackme")
    c.unlink()                                   # players get the binary only


def g02(flag, out):
    key = b"K3y!"
    enc = bytes(ch ^ key[i % 4] for i, ch in enumerate(flag.encode()))
    c = render("02_xor_check.c", out, ENC=c_bytes(enc), N=len(flag))
    gcc(c, out / "crackme")
    c.unlink()


def transform(data):
    out = []
    for i, ch in enumerate(data):
        x = (ch + 3 * i) & 0xFF
        x ^= 0x5A
        x = ((x << 1) | (x >> 7)) & 0xFF
        out.append(x)
    return bytes(out[::-1])


def g03(flag, out):
    c = render("03_algorithm.c", out, TARGET=c_bytes(transform(flag.encode())), N=len(flag))
    gcc(c, out / "crackme")
    c.unlink()


def g04(flag, out):
    r = random.Random("04")
    b = flag.encode()
    n = len(b)
    lines = []
    for _ in range(n + 4):                      # more equations than unknowns -> unique solution
        idx = r.sample(range(n), 3)
        co = [r.randint(1, 9) for _ in idx]
        rhs = sum(c * b[i] for c, i in zip(co, idx))
        lines.append(f"    if ({co[0]} * s[{idx[0]}] + {co[1]} * s[{idx[1]}] - {co[2]} * s[{idx[2]}] != {co[0]*b[idx[0]] + co[1]*b[idx[1]] - co[2]*b[idx[2]]}) return 0;")
    for i in range(n - 1):
        lines.append(f"    if ((s[{i}] ^ s[{i + 1}]) != {b[i] ^ b[i + 1]}) return 0;")
    c = render("04_constraints.c", out, CHECKS="\n".join(lines), N=n)
    gcc(c, out / "crackme")                     # source kept: it plays the role of the decompiler output


def g05(flag, out):
    key = [7, 13, 21, 3, 9]
    target = [ord(ch) ^ key[i % 5] ^ (i * 11 % 256) for i, ch in enumerate(flag)]
    py = render("05_checker.py", out, TARGET=target, KEY=key)
    py_compile.compile(str(py), cfile=str(out / "checker.pyc"), doraise=True)
    py.unlink()


def g06(flag, out):
    key = 0x77
    c = render("06_antidebug.c", out, ENC=c_bytes(bytes(ch ^ key for ch in flag.encode())), N=len(flag), KEY=hex(key))
    gcc(c, out / "crackme")
    c.unlink()


def g07(flag, out):
    key = 0x41
    c = render("07_packed.c", out, PASSWORD="upx_is_not_encryption", ENC=c_bytes(bytes(ch ^ key for ch in flag.encode())),
               N=len(flag), KEY=hex(key))
    gcc(c, out / "crackme.unpacked", "-static")   # static so UPX has enough to compress
    subprocess.run(["upx", "-q", "--best", "-o", str(out / "crackme"), str(out / "crackme.unpacked")], check=True, capture_output=True)
    (out / "crackme.unpacked").unlink()
    c.unlink()


def g08(flag, out):
    r = random.Random("08")
    mask = bytes(r.randrange(1, 256) for _ in flag)
    c = render("08_runtime.c", out, A=c_bytes(bytes(ch ^ m for ch, m in zip(flag.encode(), mask))), B=c_bytes(mask), N=len(flag))
    gcc(c, out / "crackme", "-s")                # stripped: no function names
    c.unlink()


GENERATORS = {"01": g01, "02": g02, "03": g03, "04": g04, "05": g05, "06": g06, "07": g07, "08": g08}
