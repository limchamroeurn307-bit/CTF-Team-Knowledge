#!/usr/bin/env python3
"""esolang.py - run Brainfuck and Ook! programs (and identify a few other esoteric languages).

    python3 esolang.py program.txt              # auto-detect bf / ook
    python3 esolang.py program.txt --lang bf --input "abc"
    python3 esolang.py program.txt --steps 50000000

Other common esolangs (not run here; use dcode.fr or tio.run): Malbolge (starts like `(=<` then `#9]~6ZY32...`),
Whitespace (only spaces/tabs/newlines), Piet (an image of colour blocks), JSFuck (`[]()!+` only),
Befunge (2D grid with `>v<^`), LOLCODE (`HAI ... KTHXBYE`), Chef (recipe text), Shakespeare (play text).
"""
import argparse
import re
import sys
from pathlib import Path


def ook_to_bf(text):
    toks = re.findall(r"Ook([.!?])", text)
    table = {".?": ">", "?.": "<", "..": "+", "!!": "-", "!.": ".", ".!": ",", "!?": "[", "?!": "]"}
    return "".join(table.get(a + b, "") for a, b in zip(toks[::2], toks[1::2]))


def run_bf(code, inp=b"", max_steps=10**8):
    prog = [c for c in code if c in "+-<>[].,"]
    jump, st = {}, []
    for i, c in enumerate(prog):
        if c == "[":
            st.append(i)
        elif c == "]":
            if not st:
                raise SyntaxError(f"unmatched ] at {i}")
            j = st.pop()
            jump[i], jump[j] = j, i
    if st:
        raise SyntaxError("unmatched [")
    tape, ptr, pc, out, ip, steps = [0] * 30000, 0, 0, bytearray(), 0, 0
    while pc < len(prog):
        c = prog[pc]
        if c == "+": tape[ptr] = (tape[ptr] + 1) & 255
        elif c == "-": tape[ptr] = (tape[ptr] - 1) & 255
        elif c == ">": ptr += 1
        elif c == "<": ptr -= 1
        elif c == ".": out.append(tape[ptr])
        elif c == ",":
            tape[ptr] = inp[ip] if ip < len(inp) else 0
            ip += 1
        elif c == "[" and tape[ptr] == 0: pc = jump[pc]
        elif c == "]" and tape[ptr]: pc = jump[pc]
        pc += 1
        steps += 1
        if steps > max_steps:
            print("[step limit reached]", file=sys.stderr)
            break
    return bytes(out)


def detect(text):
    if re.search(r"Ook[.!?]\s+Ook[.!?]", text):
        return "ook"
    body = re.sub(r"\s", "", text)
    if body and set(body) <= set("+-<>[].,") :
        return "bf"
    if text and set(text) <= set(" \t\n"):
        return "whitespace"
    if body and set(body) <= set("[]()!+"):
        return "jsfuck"
    return "unknown"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--lang", choices=["bf", "ook"])
    ap.add_argument("--input", default="")
    ap.add_argument("--steps", type=int, default=10**8)
    a = ap.parse_args()
    text = Path(a.file).read_text(errors="replace")
    lang = a.lang or detect(text)
    print(f"language: {lang}")
    if lang not in ("bf", "ook"):
        sys.exit("not run here: see the list in --help (dcode.fr / tio.run)")
    code = ook_to_bf(text) if lang == "ook" else text
    out = run_bf(code, a.input.encode(), a.steps)
    print("output:", out.decode(errors="replace"))


if __name__ == "__main__":
    main()
