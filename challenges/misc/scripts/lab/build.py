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


# ---- types 07-15 (session 7) ----
import io
import json
import random
import struct
import tarfile
import wave

MORSE = {"A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.", "G": "--.", "H": "....", "I": "..", "J": ".---",
         "K": "-.-", "L": ".-..", "M": "--", "N": "-.", "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.", "S": "...", "T": "-",
         "U": "..-", "V": "...-", "W": ".--", "X": "-..-", "Y": "-.--", "Z": "--..", "0": "-----", "1": ".----", "2": "..---",
         "3": "...--", "4": "....-", "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.", "_": "..--.-", "=": "-...-"}


def _wav(path, samples, sr):
    import numpy as np
    pcm = (np.clip(samples, -1, 1) * 30000).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())


def g07(flag, out):
    import numpy as np
    sr, unit, f = 8000, 0.06, 700
    msg = flag[5:-1].upper()                                     # Morse has no braces: the README says how to wrap it
    tone = lambda n: 0.6 * np.sin(2 * np.pi * f * np.arange(int(sr * unit * n)) / sr)
    gap = lambda n: np.zeros(int(sr * unit * n))
    parts = [gap(5)]
    for wi, word in enumerate(msg.split(" ")):
        for ci, ch in enumerate(word):
            for si, sym in enumerate(MORSE[ch]):
                parts.append(tone(1 if sym == "." else 3))
                parts.append(gap(1))
            parts.append(gap(2))                                 # letter gap = 3 units total
    parts.append(gap(5))
    x = np.concatenate(parts) + np.random.default_rng(7).normal(0, 0.02, sum(len(p) for p in parts))
    _wav(out / "beacon.wav", x, sr)
    (out / "README.txt").write_text("A beacon recorded on 700 Hz. Flag format: FLAG{message in lowercase}.\n")


DTMF = {"1": (697, 1209), "2": (697, 1336), "3": (697, 1477), "4": (770, 1209), "5": (770, 1336), "6": (770, 1477),
        "7": (852, 1209), "8": (852, 1336), "9": (852, 1477), "*": (941, 1209), "0": (941, 1336), "#": (941, 1477)}


def g08(flag, out):
    import numpy as np
    sr = 8000
    digits = "*".join(str(ord(c)) for c in flag) + "#"
    t = np.arange(int(sr * 0.08)) / sr
    parts = []
    for d in digits:
        lo, hi = DTMF[d]
        parts += [0.4 * np.sin(2 * np.pi * lo * t) + 0.4 * np.sin(2 * np.pi * hi * t), np.zeros(int(sr * 0.05))]
    x = np.concatenate(parts) + np.random.default_rng(8).normal(0, 0.02, sum(len(p) for p in parts))
    _wav(out / "phonecall.wav", x, sr)


def _keccak(b):
    from Crypto.Hash import keccak
    return keccak.new(digest_bits=256, data=b).digest()


def g10(flag, out):
    owner = "0x" + "5b38da6a701c568545dcfcb03fcb875f56beddc4"
    pw = flag.encode()
    slots = {0: bytes(12) + bytes.fromhex(owner[2:]), 1: (1).to_bytes(32, "big")}
    slots[2] = (len(pw) * 2 + 1).to_bytes(32, "big")             # long string (> 31 bytes): length*2+1, data at keccak(slot)
    base = int.from_bytes(_keccak((2).to_bytes(32, "big")), "big")
    for i in range(0, len(pw), 32):
        slots[base + i // 32] = pw[i:i + 32].ljust(32, b"\0")
    dump = {hex(k): "0x" + v.hex() for k, v in slots.items()}
    for k in (3, 4):
        dump[hex(k)] = "0x" + bytes(32).hex()
    (out / "Vault.sol").write_text(
        "// SPDX-License-Identifier: MIT\npragma solidity ^0.8.20;\n\ncontract Vault {\n"
        "    address public owner;        // slot 0\n    bool public locked = true;   // slot 1\n"
        "    string private password;     // slot 2: 'private' only means other contracts can't read it\n\n"
        "    constructor(string memory _pw) { owner = msg.sender; password = _pw; }\n\n"
        "    function unlock(string calldata _pw) external {\n"
        "        require(keccak256(bytes(_pw)) == keccak256(bytes(password)), \"wrong\");\n        locked = false;\n    }\n}\n")
    (out / "storage_dump.json").write_text(json.dumps({"contract": "0x7a3b9f2c1e5d4a6b8c0d2e4f6a8b0c2d4e6f8a0b", "network": "lab-devnet",
        "note": "results of eth_getStorageAt(contract, slot, 'latest') for every non-empty slot", "storage": dump}, indent=1) + "\n")


def _tar(members):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as tf:
        for name, data in members:
            ti = tarfile.TarInfo(name); ti.mtime = 1773446400
            if data is None:
                ti.type = tarfile.DIRTYPE; ti.mode = 0o755; tf.addfile(ti)
            else:
                ti.size = len(data); ti.mode = 0o644; tf.addfile(ti, io.BytesIO(data))
    return buf.getvalue()


def g11(flag, out):
    import hashlib
    layers = [
        [("app", None), ("app/server.py", b"print('serving')\n"), ("app/requirements.txt", b"flask==3.0.3\n")],
        [("app/.env", f"DB_PASSWORD={flag}\n".encode())],
        [("app/.wh..env", b""), ("app/README.md", b"# webapp\nSecrets now come from the orchestrator.\n")],
    ]
    blobs = [_tar(m) for m in layers]
    ids = [hashlib.sha256(b).hexdigest() for b in blobs]
    hist = [{"created": "2026-03-10T09:00:00Z", "created_by": "/bin/sh -c #(nop) COPY dir:app in /app"},
            {"created": "2026-03-10T09:01:00Z", "created_by": "/bin/sh -c #(nop) COPY file:.env in /app/.env"},
            {"created": "2026-03-10T09:02:00Z", "created_by": "/bin/sh -c rm /app/.env && echo '# webapp' > /app/README.md"},
            {"created": "2026-03-10T09:02:01Z", "created_by": "/bin/sh -c #(nop)  CMD [\"python3\" \"/app/server.py\"]", "empty_layer": True}]
    config = json.dumps({"architecture": "amd64", "os": "linux", "config": {"Cmd": ["python3", "/app/server.py"], "Env": ["PATH=/usr/bin:/bin"]},
                         "history": hist, "rootfs": {"type": "layers", "diff_ids": [f"sha256:{i}" for i in ids]}}, indent=1).encode()
    cid = hashlib.sha256(config).hexdigest()
    members = [(f"{cid}.json", config)]
    for i, b in zip(ids, blobs):
        members += [(i, None), (f"{i}/layer.tar", b)]
    members.append(("manifest.json", json.dumps([{"Config": f"{cid}.json", "RepoTags": ["lab/webapp:1.0"],
                                                  "Layers": [f"{i}/layer.tar" for i in ids]}]).encode()))
    (out / "webapp.tar").write_bytes(_tar(members))
    (out / "README.txt").write_text("webapp.tar: `docker save lab/webapp:1.0` of an image pushed to a public registry by mistake.\n")


def g12(flag, out):
    (out / "README.txt").write_text("nc 127.0.0.1 61012 : five mazes, 3 seconds each. Answer with the length of the shortest path from S to E\n"
                                    "(number of moves, up/down/left/right). Start it with `python3 run_all.py --serve`.\n")


def g13(flag, out):
    from Crypto.Util.number import bytes_to_long, getPrime
    r = random.Random(13)
    x = bytes_to_long(flag.encode())
    mods = []
    while len(mods) < 6:
        p = getPrime(64, randfunc=r.randbytes)
        if p not in mods:
            mods.append(p)
    lines = ["The vault opens with the smallest positive x that satisfies all six conditions.",
             "Convert x to bytes (big-endian) to read the combination.", ""]
    lines += [f"x mod {m} = {x % m}" for m in mods]
    (out / "lock.txt").write_text("\n".join(lines) + "\n")


XLAT = b"dsfd;kfoA,.iyewrkldJKDHSUBsgvca69834ncxv9873254k;fg87"


def _type7(pw, seed):
    return f"{seed:02d}" + "".join(f"{c ^ XLAT[(seed + i) % len(XLAT)]:02X}" for i, c in enumerate(pw.encode()))


def g14(flag, out):
    cfg = f"""!
version 15.7
service password-encryption
hostname LAB-EDGE-01
!
enable secret 5 $1$mERr$hx5rVt7rPNoS4wqbXKX7m0
!
username netops privilege 15 secret 9 $9$nhEmQVczB7dqsO$X.HsgL6x1il0RxkOSSvyQYwucySCt7qFm4v7pqCxkKM
username backup privilege 1 password 7 {_type7(flag, 7)}
!
interface GigabitEthernet0/0
 description WAN
 ip address 198.51.100.2 255.255.255.252
!
interface GigabitEthernet0/1
 description LAN
 ip address 10.10.20.1 255.255.255.0
!
ip route 0.0.0.0 0.0.0.0 198.51.100.1
snmp-server community publ1c RO
line vty 0 4
 login local
 transport input ssh telnet
!
end
"""
    (out / "running-config.txt").write_text(cfg)


def g15(flag, out):
    import zipfile
    morse = " / ".join(" ".join(MORSE[c] for c in chunk) for chunk in [base64.b32encode(flag.encode()).decode()])
    zbuf = io.BytesIO()
    with zipfile.ZipFile(zbuf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(zipfile.ZipInfo("radio_log.txt", date_time=(2026, 3, 14, 3, 0, 0)), f"intercepted transmission:\n{morse}\n")
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (360, 200), (20, 30, 60))
    ImageDraw.Draw(img).text((20, 90), "JOIN THE RADIO CLUB", fill=(240, 220, 120))
    b = io.BytesIO(); img.save(b, "PNG")
    (out / "poster.png").write_bytes(b.getvalue() + zbuf.getvalue())


GENERATORS.update({"07": g07, "08": g08, "10": g10, "11": g11, "12": g12, "13": g13, "14": g14, "15": g15})
