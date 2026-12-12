"""Helpers for OSINT lab solves."""
import socket
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB.parents[2] / "shared" / "scripts"))
from labkit import step, show, find_flag, done  # noqa: E402,F401


def pub(nn, name):
    return LAB / "public" / nn / name
