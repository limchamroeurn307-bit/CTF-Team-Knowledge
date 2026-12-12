"""03 Esoteric languages: only + - < > [ ] . , -> Brainfuck. Run it in a small interpreter (no input needed)."""
from common import pub, step, show, done, find_flag

code = pub("03", "program.txt").read_text()
show("characters used", sorted(set(code) - {"\n"}))
step("Interpret: 30000 cells, pointer, loops matched with a stack")
prog = [c for c in code if c in "+-<>[].,"]
jump, stack = {}, []
for i, c in enumerate(prog):
    if c == "[":
        stack.append(i)
    elif c == "]":
        j = stack.pop()
        jump[i], jump[j] = j, i
tape, ptr, pc, out = [0] * 30000, 0, 0, []
while pc < len(prog):
    c = prog[pc]
    if c == "+": tape[ptr] = (tape[ptr] + 1) % 256
    elif c == "-": tape[ptr] = (tape[ptr] - 1) % 256
    elif c == ">": ptr += 1
    elif c == "<": ptr -= 1
    elif c == ".": out.append(chr(tape[ptr]))
    elif c == "[" and tape[ptr] == 0: pc = jump[pc]
    elif c == "]" and tape[ptr] != 0: pc = jump[pc]
    pc += 1
text = "".join(out)
show("output", text)
done(find_flag(text))
