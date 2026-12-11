"""Shared helpers for crypto-lab generators and solves: English scoring, deterministic RNG."""
import math
import random
from collections import Counter
from pathlib import Path

LAB = Path(__file__).resolve().parent
PUBLIC = LAB / "public"            # artifacts a player receives (one folder per challenge)
CORPUS = (LAB / "data" / "english_corpus.txt").read_text()

# Standard English letter frequencies (%), widely published (e.g. Lewand 2000).
ENGLISH_FREQ = dict(zip("abcdefghijklmnopqrstuvwxyz",
    [8.17, 1.49, 2.78, 4.25, 12.70, 2.23, 2.02, 6.09, 6.97, 0.15, 0.77, 4.03, 2.41,
     6.75, 7.51, 1.93, 0.10, 5.99, 6.33, 9.06, 2.76, 0.98, 2.36, 0.15, 1.97, 0.07]))


def rng(seed: str) -> random.Random:
    return random.Random(seed)


def letters(s: str) -> str:
    return "".join(c for c in s.lower() if c.isalpha())


def chi_squared(text: str) -> float:
    """Lower = closer to English letter distribution."""
    t = letters(text)
    if not t:
        return float("inf")
    c = Counter(t)
    n = len(t)
    return sum((c.get(ch, 0) - n * p / 100) ** 2 / (n * p / 100) for ch, p in ENGLISH_FREQ.items())


def index_of_coincidence(text: str) -> float:
    t = letters(text)
    n = len(t)
    if n < 2:
        return 0.0
    c = Counter(t)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


class Quadgrams:
    """Log-probability scorer trained on the bundled corpus (letters only)."""

    def __init__(self, corpus: str = CORPUS):
        t = letters(corpus)
        grams = Counter(t[i:i + 4] for i in range(len(t) - 3))
        total = sum(grams.values())
        self.logp = {g: math.log10(v / total) for g, v in grams.items()}
        self.floor = math.log10(0.01 / total)

    def score(self, text: str) -> float:
        t = letters(text)
        lp, fl = self.logp, self.floor
        return sum(lp.get(t[i:i + 4], fl) for i in range(len(t) - 3))


def printable_score(b: bytes) -> float:
    """Score bytes as English-like text (used for XOR / stream-cipher attacks)."""
    common = b"etaoin shrdlu"
    s = 0.0
    for x in b:
        if x in common or x in common.upper():
            s += 2
        elif 32 <= x < 127:
            s += 1
        elif x in (9, 10, 13):
            s += 0.5
        else:
            s -= 10
    return s
