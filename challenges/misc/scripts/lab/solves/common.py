"""Helpers for misc lab solves."""
import socket
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB.parents[2] / "shared" / "scripts"))
from labkit import step, show, find_flag, done  # noqa: E402,F401


def pub(nn, name):
    return LAB / "public" / nn / name


class Conn:
    """Minimal nc: line-based talk to a local service."""
    def __init__(self, port):
        self.s = socket.create_connection(("127.0.0.1", port))
        self.f = self.s.makefile("rwb", buffering=0)

    def line(self):
        return self.f.readline().decode().rstrip("\n")

    def send(self, text):
        self.f.write((text + "\n").encode())

    def rest(self):
        return self.f.read().decode(errors="replace")
