"""03 Algorithm reversing: invert transform() step by step (reverse order, inverse operations)."""
from common import pub, run, step, show, done, find_flag
from pwn import ELF, context

context.log_level = "error"
elf = ELF(str(pub("03")), checksec=False)
step("From the decompiler: x = (c + 3i); x ^= 0x5A; x = rol(x, 1); then the whole array is reversed")
raw = elf.read(elf.symbols["target"], 64)
step("Length check in main(): n != 31 -> take the first 31 bytes of target")
import re, subprocess
asm = subprocess.run(["objdump", "-d", "-M", "intel", "--no-show-raw-insn", str(pub("03"))], capture_output=True, text=True).stdout
n = int(re.search(r"cmp +DWORD PTR \[rbp-0x[0-9a-f]+\],(0x[0-9a-f]+)", asm.split("<main>:")[1]).group(1), 16)
show("length", n)
target = raw[:n]
tmp = target[::-1]                                   # undo the reversal
flag = ""
for i, x in enumerate(tmp):
    x = ((x >> 1) | (x << 7)) & 0xFF                 # ror 1 undoes rol 1
    x ^= 0x5A                                        # XOR undoes XOR
    flag += chr((x - 3 * i) & 0xFF)                  # subtract undoes add
show("recovered", flag)
step("Confirm with the binary")
show("crackme says", run(pub("03"), flag + "\n").strip())
done(find_flag(flag))
