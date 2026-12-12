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


# ---- types 09-21 (session 7) ----
import base64
import gzip
import io
import json
import os
import struct
import tarfile
import zlib


def _keep_only(out, *names):
    for p in out.iterdir():
        if p.name not in names:
            p.unlink() if p.is_file() else shutil.rmtree(p)


def g09(flag, out):
    out = Path(out).resolve()
    enc = bytes(ch ^ ((0x20 + i * 7) & 0xFF) for i, ch in enumerate(flag.encode()))
    src = render("09_go_check.go", out, ENC=c_bytes(enc))
    env = dict(os.environ, GOCACHE=str(out / ".gocache"), GOPATH=str(out / ".gopath"), CGO_ENABLED="0", GO111MODULE="off")
    subprocess.run(["go", "build", "-o", str(out / "crackme"), str(src)], check=True, capture_output=True, env=env, cwd=out)
    _keep_only(out, "crackme")


def g10(flag, out):
    out = Path(out).resolve()
    rotl = lambda x, n: ((x << n) | (x >> (8 - n))) & 0xFF
    secret = bytes(rotl(ch ^ ((i * 13) & 0xFF), 3) for i, ch in enumerate(flag.encode()))
    src = render("10_rust_check.rs", out, ENC=c_bytes(secret), N=len(secret))
    subprocess.run(["rustc", "--crate-name", "crackme", "-C", "opt-level=1", "-o", str(out / "crackme"), str(src)], check=True, capture_output=True, cwd=out)
    _keep_only(out, "crackme")


def g11(flag, out):
    out = Path(out).resolve()
    data = [((ord(c) * 3 + i) ^ 0x55) for i, c in enumerate(flag)]
    src = render("11_Checker.java", out, ENC=", ".join(map(str, data)))
    (out / "Checker.java").write_text(src.read_text()); src.unlink()
    subprocess.run(["javac", "-d", str(out), str(out / "Checker.java")], check=True, capture_output=True)
    subprocess.run(["jar", "cfe", str(out / "checker.jar"), "Checker", "Checker.class"], check=True, capture_output=True, cwd=out)
    _keep_only(out, "checker.jar")


def g12(flag, out):
    r = random.Random("12")
    key = [r.randrange(1, 256) for _ in range(5)]
    target = "".join(f"{ord(c) ^ key[i % 5] ^ i:02x}" for i, c in enumerate(flag))
    stage2 = (SRC / "12_checker_stage2.js").read_text().replace("@KEY@", ", ".join(map(str, key))).replace("@TARGET@", target)
    b64 = base64.b64encode(stage2.encode()).decode()
    chunks = [b64[i:i + 24] for i in range(0, len(b64), 24)]
    n = 0x1f3 % len(chunks) + 1                       # the decoder rotates left n-1 times
    stored = chunks[-(n - 1):] + chunks[:-(n - 1)] if n > 1 else chunks
    arr = ",".join("'" + "".join(f"\\x{ord(c):02x}" for c in ch) + "'" for ch in stored)
    (out / "checker.js").write_text(
        "// usage: node checker.js <flag>\n"
        f"var _0x3f9a=[{arr}];(function(_0x1,_0x2){{while(--_0x2){{_0x1['push'](_0x1['shift']());}}}}(_0x3f9a,{n}));"
        "eval(Buffer['from'](_0x3f9a['join'](''),'\\x62\\x61\\x73\\x65\\x36\\x34')['toString']());"
        "console['log'](check(process['argv'][2]||'')?'Correct!':'Nope.');\n")


def _uleb(n):
    b = bytearray()
    while True:
        x = n & 0x7F; n >>= 7
        b.append(x | (0x80 if n else 0))
        if not n:
            return bytes(b)


def _sleb(n):
    b = bytearray()
    while True:
        x = n & 0x7F; n >>= 7
        done = (n == 0 and not x & 0x40) or (n == -1 and x & 0x40)
        b.append(x | (0 if done else 0x80))
        if done:
            return bytes(b)


def g13(flag, out):
    f = flag.encode(); n = len(f); k = 0x42
    expected = bytes((((c ^ k) + i) & 0xFF) for i, c in enumerate(f))
    sec = lambda i, body: bytes([i]) + _uleb(len(body)) + body
    vec = lambda items: _uleb(len(items)) + b"".join(items)
    name = lambda s: _uleb(len(s)) + s.encode()
    body = (b"\x01\x01\x7f"                                                   # 1 local i32 ($i)
            + b"\x20\x00\x41" + _sleb(n) + b"\x47\x04\x40\x41\x00\x0f\x0b"      # if (len != n) return 0
            + b"\x02\x40\x03\x40"                                             # block loop
            + b"\x20\x01\x20\x00\x4f\x0d\x01"                                  # if (i >= len) break
            + b"\x20\x01\x2d\x00\x00"                                          # mem[i]
            + b"\x41" + _sleb(k) + b"\x73"                                     # ^ k
            + b"\x20\x01\x6a\x41" + _sleb(255) + b"\x71"                       # + i, & 255
            + b"\x20\x01\x2d\x00" + _uleb(1024)                                # mem[1024 + i]
            + b"\x47\x04\x40\x41\x00\x0f\x0b"                                  # if != return 0
            + b"\x20\x01\x41\x01\x6a\x21\x01\x0c\x00\x0b\x0b"                  # i++ ; continue
            + b"\x41\x01\x0b")                                                 # return 1
    wasm = (b"\x00asm\x01\x00\x00\x00"
            + sec(1, vec([b"\x60\x01\x7f\x01\x7f"]))
            + sec(3, vec([b"\x00"]))
            + sec(5, vec([b"\x00\x01"]))
            + sec(7, vec([name("check") + b"\x00\x00", name("memory") + b"\x02\x00"]))
            + sec(10, vec([_uleb(len(body)) + body]))
            + sec(11, vec([b"\x00\x41" + _sleb(1024) + b"\x0b" + _uleb(n) + expected])))
    (out / "checker.wasm").write_bytes(wasm)
    (out / "run.js").write_text(
        "// usage: node run.js <flag>  (loads checker.wasm, copies the input to memory[0..], calls check(len))\n"
        "const fs = require('fs');\n"
        "WebAssembly.instantiate(fs.readFileSync(__dirname + '/checker.wasm')).then(({ instance }) => {\n"
        "  const s = Buffer.from(process.argv[2] || '');\n"
        "  new Uint8Array(instance.exports.memory.buffer).set(s, 0);\n"
        "  console.log(instance.exports.check(s.length) ? 'Correct!' : 'Nope.');\n"
        "});\n")


def g14(flag, out):
    r = random.Random("14")
    f = flag.encode(); code = bytearray()
    for i in r.sample(range(len(f)), len(f)):
        k, a, n = r.randrange(1, 256), r.randrange(1, 256), r.randrange(1, 8)
        x = ((f[i] ^ k) + a) & 0xFF
        x = ((x << n) | (x >> (8 - n))) & 0xFF
        code += bytes([0x01, i, 0x02, k, 0x03, a, 0x04, n, 0x05, x])
    code += b"\xff"
    c = render("14_vm.c", out, CODE=c_bytes(code), N=len(f))
    gcc(c, out / "crackme"); c.unlink()


def g15(flag, out):
    r = random.Random("15")
    f = flag.encode(); lines = []
    for i in r.sample(range(len(f)), len(f)):
        a, b = r.randrange(1, 256), r.randrange(1, 100)
        lines.append(f"    if ((unsigned char)((s[{i}] ^ {a:#04x}) + {b}) != {((f[i] ^ a) + b) & 0xFF:#04x}) {{ puts(\"Nope.\"); return 0; }}")
        if r.random() < 0.3 and i + 1 < len(f):
            lines.append(f"    if (s[{i}] + s[{i + 1}] != {f[i] + f[i + 1]}) {{ if (s[{i}] & 1) puts(\"Almost.\"); else puts(\"Nope.\"); return 0; }}")
    lines.append(f"    if (s[{len(f)}] != '\\n' && s[{len(f)}] != 0) {{ puts(\"Nope.\"); return 0; }}")
    c = render("15_maze.c", out, CHECKS="\n".join(lines))
    gcc(c, out / "crackme"); c.unlink()


def g16(flag, out):
    c = render("16_antivm.c", out, ENC=c_bytes(bytes(ch ^ 0x3C for ch in flag.encode())))
    gcc(c, out / "sample"); c.unlink()


def g17(flag, out):
    from elftools.elf.elffile import ELFFile
    build = "\n".join(f"    f[{i}] = {ch:#04x};" for i, ch in enumerate(flag.encode()))
    c = render("17_selfmod.c", out, N=len(flag), BUILD=build)
    gcc(c, out / "crackme", "-no-pie"); c.unlink()
    data = bytearray((out / "crackme").read_bytes())
    with open(out / "crackme", "rb") as fh:
        s = ELFFile(fh).get_section_by_name("secret")
        off, size = s["sh_offset"], s["sh_size"]
    for i in range(off, off + size):
        data[i] ^= 0xA7
    (out / "crackme").write_bytes(data)


def g18(flag, out):
    c = render("18_client.c", out)
    gcc(c, out / "client"); c.unlink()
    (out / "README.txt").write_text("Our client talks to the device on 127.0.0.1:62018 (start it with `python3 run_all.py --serve`).\n"
                                    "An old admin note says command type 3 with the text 'getflag' still works on the server,\n"
                                    "but the client cannot send it. Work out the packet format from the client.\n")


def g19(flag, out):
    r = random.Random("19")
    key = b"rt-lab1300"
    enc = base64.b64encode(bytes(c ^ key[i % len(key)] for i, c in enumerate(flag.encode()))).decode()
    files = {
        "etc/passwd": "root:x:0:0:root:/root:/bin/sh\nadmin:x:1000:1000::/home/admin:/bin/sh\n",
        "etc/banner": "RT-LAB1 router firmware 1.0.7\n",
        "etc/config/admin.cfg": f"username=admin\npassword_enc={enc}\n",
        "www/cgi-bin/login.lua": ("-- decode the stored admin password (vendor 'encryption')\n"
                                  f"local KEY = \"{key.decode()}\"\n"
                                  "local function decode(b64)\n  local raw = base64_decode(b64)\n  local out = {}\n"
                                  "  for i = 1, #raw do\n    out[i] = string.char(bit.bxor(raw:byte(i), KEY:byte((i - 1) % #KEY + 1)))\n  end\n"
                                  "  return table.concat(out)\nend\n"),
        "usr/sbin/startup.sh": "#!/bin/sh\n/usr/sbin/httpd -h /www -p 80 &\n",
    }
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as tf:
        for name, text in files.items():
            data = text.encode(); ti = tarfile.TarInfo("rootfs/" + name); ti.size = len(data); ti.mtime = 1700000000
            ti.mode = 0o755 if name.endswith((".sh", ".lua")) else 0o644
            tf.addfile(ti, io.BytesIO(data))
    fs = gzip.compress(buf.getvalue(), mtime=0)
    while True:
        kernel = bytes(r.randrange(256) for _ in range(0x8000))
        if b"\x1f\x8b\x08" not in kernel:
            break
    body = kernel + fs
    header = (b"FWIMG\x00" + struct.pack("<H", 0x0107) + b"RT-LAB1".ljust(16, b"\x00")
              + struct.pack("<III", len(body), zlib.crc32(body), 0x40)).ljust(0x40, b"\xff")
    (out / "firmware.bin").write_bytes(header + body)


def g20(flag, out):
    c = render("20_game.c", out, ENC=c_bytes(bytes(ch ^ 0x42 for ch in flag.encode())))
    gcc(c, out / "game"); c.unlink()
    rec = b"SAVE" + struct.pack("<HHI", 1, 7, 150) + b"player1".ljust(16, b"\x00")
    (out / "save.dat").write_bytes(rec + struct.pack("<I", zlib.crc32(rec)))


def g21(flag, out):
    key = b"lab-implant-2026"                     # 16 bytes: the openssl enc CLI only takes 128-bit RC4 keys
    cfg = json.dumps({"c2": "https://c2.lab.invalid:8443/beacon", "campaign": flag, "sleep": 60}).encode()
    S = list(range(256)); j = 0
    for i in range(256):
        j = (j + S[i] + key[i % len(key)]) & 255; S[i], S[j] = S[j], S[i]
    i = j = 0; ct = bytearray()
    for b in cfg:
        i = (i + 1) & 255; j = (j + S[i]) & 255; S[i], S[j] = S[j], S[i]; ct.append(b ^ S[(S[i] + S[j]) & 255])
    kl = "\n".join(f"    key[{n}] = {ch:#04x};" for n, ch in enumerate(key))
    c = render("21_implant.c", out, CONFIG=c_bytes(ct), KL=len(key), KEY=kl)
    gcc(c, out / "implant"); c.unlink()


GENERATORS.update({"09": g09, "10": g10, "11": g11, "12": g12, "13": g13, "14": g14, "15": g15, "16": g16,
                   "17": g17, "18": g18, "19": g19, "20": g20, "21": g21})
