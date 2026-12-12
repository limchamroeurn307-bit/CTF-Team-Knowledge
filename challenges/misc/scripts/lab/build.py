"""Create the misc challenge files in public/NN/ (services for 04 and 06 are in services.py)."""
import base64
import codecs
import zlib
from pathlib import Path


def g01(flag, out):
    data = flag.encode()
    data = codecs.encode(data.decode(), "rot13").encode()        # 1 rot13
    data = zlib.compress(data, 9)                                 # 2 zlib
    data = base64.b85encode(data)                                 # 3 base85
    data = data.hex()[::-1].encode()                              # 4 hex, reversed
    data = base64.b32encode(data)                                 # 5 base32
    (out / "message.txt").write_bytes(data + b"\n")


def g02(flag, out):
    import qrcode
    from PIL import ImageOps
    img = qrcode.make(flag, box_size=8, border=4).convert("L")
    ImageOps.invert(img).save(out / "badge.png")                  # white modules on black: many scanners fail


def g03(flag, out):
    code, cur = [], 0
    for ch in flag.encode():                                      # simple BF generator: move the cell to each value
        diff = ch - cur
        code.append(("+" if diff > 0 else "-") * abs(diff) + ".")
        cur = ch
    bf = "".join(code)
    lines = [bf[i:i + 64] for i in range(0, len(bf), 64)]
    (out / "program.txt").write_text("\n".join(lines) + "\n")


ZW = {"0": "​", "1": "‌"}


def g05(flag, out):
    bits = "".join(f"{b:08b}" for b in flag.encode())
    hidden = "".join(ZW[b] for b in bits)
    cover = "Thanks for joining the meeting today. Slides are in the shared folder.\nSee you next week!"
    (out / "note.txt").write_text(cover[:20] + hidden + cover[20:] + "\n", encoding="utf-8")


def g04(flag, out):
    (out / "README.txt").write_text("nc 127.0.0.1 61004 - answer 30 arithmetic questions, 2 seconds each.\n")


def g06(flag, out):
    (out / "README.txt").write_text("nc 127.0.0.1 61006 - a calculator that evaluates your expression.\n"
                                    "Blocked words: import, open, exec, eval, os, system, flag. No builtins. The flag is in flag.txt.\n")


GENERATORS = {"01": g01, "02": g02, "03": g03, "04": g04, "05": g05, "06": g06}
