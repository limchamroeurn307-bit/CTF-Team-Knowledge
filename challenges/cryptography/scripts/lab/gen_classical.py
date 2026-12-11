"""Generators for 01-15 (classical ciphers and encodings). Each writes PUBLIC/<NN>/ artifacts
from the flag using a fixed seed, so the artifacts (and the documented outputs) are reproducible."""
import base64
import json
import struct
import unicodedata
import zlib

from lablib import rng

TEXT_A = ("Every team that plays capture the flag learns the same lesson sooner or later. The fastest "
          "solver is not the person who knows the most tools, but the person who reads the challenge "
          "carefully, writes down what they observe, and tests one idea at a time. When something does "
          "not work, a good player asks why it failed before trying the next thing. Our coach likes to "
          "say that a wrong answer with good notes is more useful than a lucky answer with no notes at "
          "all, because the notes can be shared and the luck cannot. Remember this during the next "
          "competition and you will waste far less time. ")
TEXT_B = ("Long before computers existed, armies and merchants needed ways to keep their messages "
          "private. A messenger could be captured, a letter could be opened, and a single careless "
          "word could cost a battle or a fortune. Simple substitution systems replaced each letter "
          "with another letter, and for a while they seemed impossible to read. Then somebody noticed "
          "that some letters appear much more often than others, and that the most common symbols in "
          "a secret message probably stand for the most common letters of the language. That single "
          "observation turned many unbreakable systems into puzzles that a patient person could solve "
          "in an afternoon. ")


def write(out, name, data):
    out.mkdir(parents=True, exist_ok=True)
    p = out / name
    p.write_bytes(data) if isinstance(data, bytes) else p.write_text(data)


def shift_letters(s, k):
    out = []
    for c in s:
        if "a" <= c <= "z":
            out.append(chr((ord(c) - 97 + k) % 26 + 97))
        elif "A" <= c <= "Z":
            out.append(chr((ord(c) - 65 + k) % 26 + 65))
        else:
            out.append(c)
    return "".join(out)


def c01(flag, out):
    k = rng("01").randrange(1, 26)
    write(out, "ciphertext.txt", shift_letters(f"The flag is {flag}", k) + "\n")


def c02(flag, out):
    key = "lantern"
    pt = TEXT_A + "The flag is " + flag
    res, i = [], 0
    for c in pt:
        if c.isalpha():
            base = 65 if c.isupper() else 97
            res.append(chr((ord(c) - base + ord(key[i % len(key)]) - 97) % 26 + base))
            i += 1
        else:
            res.append(c)
    write(out, "ciphertext.txt", "".join(res) + "\n")


def c03(flag, out):
    a, b = 17, 8
    res = []
    for c in flag:
        if c.isalpha():
            base = 65 if c.isupper() else 97
            res.append(chr((a * (ord(c) - base) + b) % 26 + base))
        else:
            res.append(c)
    write(out, "ciphertext.txt", "".join(res) + "\n")
    write(out, "README.txt", "Encrypted with an affine cipher E(x) = (a*x + b) mod 26. Flag format FLAG{...}\n")


def c04(flag, out):
    r = rng("04")
    perm = list("abcdefghijklmnopqrstuvwxyz")
    r.shuffle(perm)
    table = str.maketrans("abcdefghijklmnopqrstuvwxyz" + "abcdefghijklmnopqrstuvwxyz".upper(),
                          "".join(perm) + "".join(perm).upper())
    pt = TEXT_B + "the flag is " + flag
    write(out, "ciphertext.txt", pt.translate(table) + "\n")


def c05(flag, out):
    key = [2, 0, 3, 1, 4]                     # column read order
    pt = ("meet at the old bridge after sunset and bring the map " + flag).replace(" ", "_")
    cols = len(key)
    pt += "x" * (-len(pt) % cols)
    rows = [pt[i:i + cols] for i in range(0, len(pt), cols)]
    ct = "".join("".join(r[k] for r in rows) for k in key)
    write(out, "ciphertext.txt", ct + "\n")
    write(out, "README.txt", "Columnar transposition. Spaces were replaced by underscores before encryption.\n")


def c06(flag, out):
    r = rng("06")
    # three unknown ciphertexts: one Caesar, one transposition (reversed in blocks), one Vigenere
    sample = TEXT_B[:420]
    caesar = shift_letters(sample + " flag part one is " + flag[:12], 11)
    trans = "".join(sample[i:i + 7][::-1] for i in range(0, len(sample), 7))
    key = "quartz"
    vig, i = [], 0
    for c in sample:
        if c.isalpha():
            vig.append(chr((ord(c.lower()) - 97 + ord(key[i % 6]) - 97) % 26 + 97)); i += 1
        else:
            vig.append(c)
    order = ["A", "B", "C"]
    texts = {"A": "".join(vig), "B": caesar, "C": trans}
    write(out, "mystery_A.txt", texts["A"] + "\n")
    write(out, "mystery_B.txt", texts["B"] + "\n")
    write(out, "mystery_C.txt", texts["C"] + "\n")
    write(out, "README.txt", "Three intercepted messages, three different ciphers. One of them contains the "
                             f"first part of the flag; the rest of the flag is: {flag[12:]}\n")


def c07(flag, out):
    key = rng("07").randbytes(12)
    png = (b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR" + struct.pack(">II", 64, 64) + b"\x08\x02\x00\x00\x00"
           + struct.pack(">I", zlib.crc32(b"IHDR" + struct.pack(">II", 64, 64) + b"\x08\x02\x00\x00\x00"))
           + b"\x00\x00\x00\x00tEXt" + b"Comment\x00" + flag.encode() + b"\x00\x00\x00\x00IEND\xaeB`\x82")
    enc = bytes(b ^ key[i % len(key)] for i, b in enumerate(png))
    write(out, "secret.png.enc", enc)
    write(out, "README.txt", "We encrypted our logo with a repeating-key XOR. The key is short. Good luck.\n")


def c08(flag, out):
    data = flag.encode()
    for i in range(20):
        data = base64.b64encode(data) if i % 3 else base64.urlsafe_b64encode(data).rstrip(b"=")
    write(out, "blob.txt", data.decode() + "\n")


def c09(flag, out):
    b = flag.encode() + b"\x00" * (-len(flag) % 4)
    words = struct.unpack(f"<{len(b) // 4}I", b)
    write(out, "dump.txt", " ".join(f"0x{w:08x}" for w in words) + "\n")
    write(out, "README.txt", "Memory dump of a uint32_t array from an x86 program.\n")


def c10(flag, out):
    bits = "".join(f"{ord(c):07b}" for c in flag)
    write(out, "bits.txt", bits + "\n")


def c11(flag, out):
    inner = flag[5:-1]
    part1 = " ".join(str(ord(c)) for c in "FLAG{")
    part2 = "".join(f"\\u{ord(c):04x}" for c in inner[:8])
    part3 = "".join(chr(ord(c) + 0xFEE0) if "!" <= c <= "~" else c for c in inner[8:])  # fullwidth
    write(out, "message.txt", f"{part1} | {part2} | {part3} | {ord('}')}\n")
    write(out, "README.txt", "The message mixes several representations of text. Assemble the flag.\n")


def c12(flag, out):
    std = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
    r = rng("12")
    custom = list(std)
    r.shuffle(custom)
    custom = "".join(custom)
    enc = base64.b64encode(flag.encode()).decode().translate(str.maketrans(std, custom))
    write(out, "encoded.txt", enc + "\n")
    write(out, "encoder.py", f'import base64\nALPHABET = "{custom}"\nSTD = "{std}"\n'
          "def encode(b: bytes) -> str:\n"
          "    return base64.b64encode(b).decode().translate(str.maketrans(STD, ALPHABET))\n")


def c13(flag, out):
    k = rng("13").randrange(1, 256)
    write(out, "ciphertext.hex", bytes(b ^ k for b in ("Message for the team: " + flag).encode()).hex() + "\n")


def c14(flag, out):
    key = b"OBSIDIAN"
    pt = (TEXT_B + " The flag is " + flag).encode()
    ct = bytes(b ^ key[i % len(key)] for i, b in enumerate(pt))
    write(out, "ciphertext.b64", base64.b64encode(ct).decode() + "\n")


def c15(flag, out):
    def rol(x, n):
        return ((x << n) | (x >> (8 - n))) & 0xFF
    enc = []
    for i, ch in enumerate(flag.encode()):
        x = ch ^ (i * 7 & 0xFF)
        x = rol(x, 3)
        x = ((x & 0x0F) << 4) | (x >> 4)
        enc.append(x)
    write(out, "output.hex", bytes(enc).hex() + "\n")
    write(out, "encrypt.py", "def rol(x, n):\n    return ((x << n) | (x >> (8 - n))) & 0xFF\n\n"
          "def encrypt(data: bytes) -> bytes:\n    out = []\n    for i, ch in enumerate(data):\n"
          "        x = ch ^ (i * 7 & 0xFF)\n        x = rol(x, 3)\n        x = ((x & 0x0F) << 4) | (x >> 4)\n"
          "        out.append(x)\n    return bytes(out)\n")


GENERATORS = {f"{n:02d}": globals()[f"c{n:02d}"] for n in range(1, 16)}
