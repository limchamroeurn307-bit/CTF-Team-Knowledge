#!/usr/bin/env python3
"""Line-based TCP oracle services (like `nc host port` CTF challenges) on 127.0.0.1:60NN.

    python3 services.py        # start all, Ctrl+C to stop

INTENTIONALLY VULNERABLE. Bind to localhost only.
"""
import hashlib
import hmac
import socketserver
import sys
import threading
import time
from pathlib import Path

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Util.number import getPrime, bytes_to_long, long_to_bytes

sys.path.insert(0, str(Path(__file__).resolve().parent))
from flags import FLAGS  # noqa: E402
from lablib import rng  # noqa: E402


class Base(socketserver.StreamRequestHandler):
    banner = ""

    def send(self, s):
        self.wfile.write((s + "\n").encode())

    def handle(self):
        if self.banner:
            self.send(self.banner() if callable(self.banner) else self.banner)
        for raw in self.rfile:
            line = raw.decode(errors="replace").strip()
            if not line:
                continue
            cmd, _, arg = line.partition(" ")
            try:
                self.send(self.dispatch(cmd, arg.strip()))
            except Exception as e:                       # keep serving on bad input
                self.send(f"error: {type(e).__name__}")

    def dispatch(self, cmd, arg):
        return "unknown command"


# ---------------------------------------------------------------- 17 ECB cut-and-paste
K17 = rng("s17").randbytes(16)


class S17(Base):
    banner = "profile service: register <email> | login <hex>"

    def dispatch(self, cmd, arg):
        if cmd == "register":
            email = arg.replace("&", "").replace("=", "")
            prof = f"email={email}&uid=10&role=user".encode()
            return AES.new(K17, AES.MODE_ECB).encrypt(pad(prof, 16)).hex()
        if cmd == "login":
            prof = unpad(AES.new(K17, AES.MODE_ECB).decrypt(bytes.fromhex(arg)), 16).decode(errors="replace")
            fields = dict(kv.split("=", 1) for kv in prof.split("&") if "=" in kv)
            if fields.get("role") == "admin":
                return f"welcome admin: {FLAGS['17']}"
            return f"welcome {fields.get('email')} (role={fields.get('role')})"
        return super().dispatch(cmd, arg)


# ---------------------------------------------------------------- 21 DH invalid public key
_r21 = rng("s21")
P21 = getPrime(512, randfunc=_r21.randbytes)
G21 = 2
B_PRIV = _r21.getrandbits(256)


class S21(Base):
    banner = f"p = {P21}\ng = {G21}\nB = {pow(G21, B_PRIV, P21)}\nsend: A <int>"

    def dispatch(self, cmd, arg):
        if cmd != "A":
            return "send: A <int>"
        A = int(arg)
        if A in (0, 1) or not 0 < A < P21:
            return "rejected: weak public key"
        s = pow(A, B_PRIV, P21)
        key = hashlib.sha256(str(s).encode()).digest()
        iv = rng("s21iv").randbytes(16)
        return (iv + AES.new(key, AES.MODE_CBC, iv).encrypt(pad(FLAGS["21"].encode(), 16))).hex()


# ---------------------------------------------------------------- 24 truncated HMAC
K24 = rng("s24").randbytes(32)


def tag24(msg):
    return hmac.new(K24, msg.encode(), hashlib.sha256).hexdigest()[:2]     # 1 byte!


class S24(Base):
    banner = "sign <msg> | verify <msg> <tag>"

    def dispatch(self, cmd, arg):
        if cmd == "sign":
            if "admin" in arg:
                return "refused"
            return tag24(arg)
        if cmd == "verify":
            msg, _, tag = arg.rpartition(" ")
            if hmac.compare_digest(tag24(msg), tag):
                return f"valid. {FLAGS['24']}" if msg == "role=admin" else "valid"
            return "invalid"
        return super().dispatch(cmd, arg)


# ---------------------------------------------------------------- 27 textbook RSA oracle
_r27 = rng("s27")
P27, Q27 = getPrime(512, randfunc=_r27.randbytes), getPrime(512, randfunc=_r27.randbytes)
N27, E27 = P27 * Q27, 65537
D27 = pow(E27, -1, (P27 - 1) * (Q27 - 1))
C27 = pow(bytes_to_long(FLAGS["27"].encode()), E27, N27)


class S27(Base):
    banner = f"n = {N27}\ne = {E27}\nc = {C27}\ndecrypt <hex>"

    def dispatch(self, cmd, arg):
        if cmd == "decrypt":
            c = int(arg, 16) % N27
            if c == C27:
                return "nice try"
            return format(pow(c, D27, N27), "x")
        return super().dispatch(cmd, arg)


# ---------------------------------------------------------------- 39 timing leak
TOKEN39 = rng("s39").randbytes(4).hex()


class S39(Base):
    banner = "check <token>"

    def dispatch(self, cmd, arg):
        if cmd != "check":
            return super().dispatch(cmd, arg)
        for a, b in zip(arg, TOKEN39):
            if a != b:
                return "denied"
            time.sleep(0.03)                  # "expensive" per-character check
        return f"granted: {FLAGS['39']}" if arg == TOKEN39 else "denied"


# ---------------------------------------------------------------- 41 CBC padding oracle
K41 = rng("s41").randbytes(16)
IV41 = rng("s41iv").randbytes(16)
CT41 = IV41 + AES.new(K41, AES.MODE_CBC, IV41).encrypt(pad(FLAGS["41"].encode(), 16))


class S41(Base):
    banner = f"flag: {CT41.hex()}\ncheck <hex>"

    def dispatch(self, cmd, arg):
        if cmd != "check":
            return super().dispatch(cmd, arg)
        raw = bytes.fromhex(arg)
        try:
            unpad(AES.new(K41, AES.MODE_CBC, raw[:16]).decrypt(raw[16:]), 16)
            return "ok"
        except ValueError:
            return "bad padding"


# ---------------------------------------------------------------- 42 length extension
SECRET42 = rng("s42").randbytes(rng("s42len").randrange(10, 33))
MSG42 = b"user=guest&expires=2027-01-01"


class S42(Base):
    banner = f"message: {MSG42.hex()}\ntag: {hashlib.sha256(SECRET42 + MSG42).hexdigest()}\nverify <hexmsg> <hextag>"

    def dispatch(self, cmd, arg):
        if cmd != "verify":
            return super().dispatch(cmd, arg)
        m_hex, t = arg.split()
        m = bytes.fromhex(m_hex)
        if hashlib.sha256(SECRET42 + m).hexdigest() != t:
            return "invalid tag"
        return f"valid. {FLAGS['42']}" if b"admin=true" in m else "valid, but you are not admin"


# ---------------------------------------------------------------- 43 truncated-hash collision
class S43(Base):
    banner = "submit <hex m1> <hex m2>"

    def dispatch(self, cmd, arg):
        if cmd != "submit":
            return super().dispatch(cmd, arg)
        a, b = (bytes.fromhex(x) for x in arg.split())
        h = lambda m: hashlib.sha256(m).digest()[:4]
        if a != b and h(a) == h(b):
            return f"collision! {FLAGS['43']}"
        return "no collision"


# ---------------------------------------------------------------- 44 ECB byte-at-a-time
K44 = rng("s44").randbytes(16)


class S44(Base):
    banner = "encrypt <hex>"

    def dispatch(self, cmd, arg):
        if cmd != "encrypt":
            return super().dispatch(cmd, arg)
        data = bytes.fromhex(arg) + FLAGS["44"].encode()
        return AES.new(K44, AES.MODE_ECB).encrypt(pad(data, 16)).hex()


SERVICES = {6017: S17, 6021: S21, 6024: S24, 6027: S27, 6039: S39, 6041: S41, 6042: S42, 6043: S43, 6044: S44}


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main():
    servers = []
    for port, handler in SERVICES.items():
        s = Server(("127.0.0.1", port), handler)
        threading.Thread(target=s.serve_forever, daemon=True).start()
        servers.append(s)
    print("crypto services up:", ", ".join(map(str, SERVICES)), flush=True)
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
