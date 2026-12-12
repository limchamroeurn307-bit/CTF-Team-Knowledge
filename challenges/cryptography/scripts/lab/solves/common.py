"""Helpers for crypto-lab solves. Solves read ONLY public/<NN>/ files or talk to the services."""
import re
import socket
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB))
FLAG_RE = re.compile(r"FLAG\{[^}]+\}")


def pub(nn: str, name: str, mode="r"):
    p = LAB / "public" / nn / name
    return p.read_bytes() if mode == "rb" else p.read_text()


def step(msg):
    print(f"[*] {msg}")


def show(label, val, limit=300):
    s = str(val).strip()
    print(f"    {label}: {s[:limit]}{' ...[truncated]' if len(s) > limit else ''}")


def find_flag(x):
    if isinstance(x, (bytes, bytearray)):
        x = x.decode(errors="replace")
    m = FLAG_RE.search(x or "")
    return m.group(0) if m else None


def done(flag):
    print(f"[+] FLAG: {flag}" if flag else "[-] flag not found")


class Remote:
    """Minimal `nc` replacement: send a line, read a line."""

    def __init__(self, port, host="127.0.0.1"):
        self.s = socket.create_connection((host, port))
        self.f = self.s.makefile("rwb", buffering=0)

    def recvline(self) -> str:
        return self.f.readline().decode().rstrip("\n")

    def recvlines(self, n):
        return [self.recvline() for _ in range(n)]

    def ask(self, line: str) -> str:
        self.f.write((line + "\n").encode())
        return self.recvline()

    def close(self):
        self.s.close()


def aes_cbc_decrypt(key: bytes, iv_ct: bytes) -> bytes:
    """IV || ciphertext -> plaintext (PKCS#7 removed). Raises ValueError on bad padding."""
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import unpad
    return unpad(AES.new(key, AES.MODE_CBC, iv_ct[:16]).decrypt(iv_ct[16:]), 16)


def try_key(key: bytes, iv_ct: bytes):
    """Decrypt and return the flag if the key is right, else None."""
    try:
        return find_flag(aes_cbc_decrypt(key, iv_ct))
    except ValueError:
        return None
