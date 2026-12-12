"""Helpers for forensics lab solves: evidence files are in public/NN/; work on copies in a temp folder."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB.parents[2] / "shared" / "scripts"))
from labkit import step, show, find_flag, done  # noqa: E402,F401


def pub(nn, name):
    return LAB / "public" / nn / name


def workdir():
    return Path(tempfile.mkdtemp(prefix="forensics-"))


def copy(src, dst_dir):
    dst = Path(dst_dir) / Path(src).name
    if Path(src).is_dir():
        shutil.copytree(src, dst)
    else:
        shutil.copy(src, dst)
    return dst


def sh(cmd, cwd=None):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd)
    return p.stdout + p.stderr
