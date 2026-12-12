"""14 Custom VM: dump the bytecode array from the binary, write a disassembler for its 6 opcodes, then
invert each LOAD/XOR/ADD/ROL/CMP group."""
from elftools.elf.elffile import ELFFile
from common import pub, sh, step, show, done, find_flag

b = pub("14")
with open(b, "rb") as f:
    elf = ELFFile(f)
    sym = elf.get_section_by_name(".symtab").get_symbol_by_name("code")[0]
    addr, size = sym["st_value"], sym["st_size"]
    sec = next(s for s in elf.iter_sections() if s["sh_addr"] <= addr < s["sh_addr"] + s["sh_size"])
    code = sec.data()[addr - sec["sh_addr"]:addr - sec["sh_addr"] + size]
show("code[]", f"{size} bytes in {sec.name}")
OPS = {1: "LOAD", 2: "XOR", 3: "ADD", 4: "ROL", 5: "CMP", 0xFF: "HALT"}
prog, pc = [], 0
while pc < len(code):
    op = code[pc]
    if op == 0xFF:
        prog.append(("HALT", None)); break
    prog.append((OPS[op], code[pc + 1])); pc += 2
step("Disassembly (first two checks)")
for name, arg in prog[:10]:
    print(f"    {name:5} {arg:#04x}" if arg is not None else f"    {name}")
flag = {}
for g in range(0, len(prog) - 1, 5):
    (_, idx), (_, k), (_, a), (_, n), (_, t) = prog[g:g + 5]
    x = ((t >> n) | (t << (8 - n))) & 0xFF                # undo ROL
    flag[idx] = chr(((x - a) & 0xFF) ^ k)                 # undo ADD, XOR
flag = "".join(flag[i] for i in sorted(flag))
show("check", sh(f"echo '{flag}' | {b}").strip())
done(find_flag(flag))
