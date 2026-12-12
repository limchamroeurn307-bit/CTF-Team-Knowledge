"""Helpers imported by lab solve scripts (solves/common.py adds this folder to sys.path)."""
import re
from pathlib import Path

FLAG_RE = re.compile(rb"FLAG\{[^}\s]{1,120}\}")


def step(msg):
    print(f"[*] {msg}", flush=True)


def show(label, val, limit=300):
    s = val if isinstance(val, str) else repr(val)
    s = s.strip()
    print(f"    {label}: {s[:limit]}{' ...[truncated]' if len(s) > limit else ''}", flush=True)


def find_flag(x):
    if isinstance(x, str):
        x = x.encode(errors="replace")
    m = FLAG_RE.search(x or b"")
    return m.group(0).decode() if m else None


def done(flag):
    print(f"[+] FLAG: {flag}" if flag else "[-] flag not found", flush=True)


def public(lab: Path, nn: str) -> Path:
    return lab / "public" / nn
