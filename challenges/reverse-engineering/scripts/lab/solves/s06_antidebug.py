"""06 Anti-debugging: patch the ptrace() check, then read the decoded flag from strcmp's argument in gdb."""
import re
import shutil
from common import pub, sh, step, show, done, find_flag, LAB, gdb_arg_at_call
from pwn import ELF, context

context.log_level = "error"
orig = pub("06")
step("Under gdb the program refuses to run:")
print("    " + sh(f"cd {orig.parent} && echo X | gdb -q -batch -ex run {orig} 2>&1 | grep -i debugger").strip())
step("Find the check: call ptrace, compare the result with -1, jump")
asm = sh(f"objdump -d -M intel --no-show-raw-insn {orig}")
main = asm.split("<main>:")[1].split("\n\n")[0]
lines = main.splitlines()
i = next(k for k, l in enumerate(lines) if "<ptrace@plt>" in l)
print("    " + "\n    ".join(l.strip() for l in lines[i:i + 3]))
jmp = next(l for l in lines[i:i + 4] if re.search(r"\tj(ne|nz)", l))
addr = int(jmp.split(":")[0], 16)
step(f"Patch the conditional jump at {hex(addr)} into an unconditional one (jne -> jmp): always take the 'not traced' path")
patched = LAB / "public" / "06" / "crackme.patched"
elf = ELF(str(orig), checksec=False)
target = int(re.search(r"j(?:ne|nz) +([0-9a-f]+)", jmp).group(1), 16)
elf.asm(addr, f"jmp {hex(target)}")
elf.save(str(patched))
patched.chmod(0o755)
step("Run the patched copy in gdb, break on strcmp, print its second argument (rsi = the decoded flag)")
gdbout = gdb_arg_at_call(patched, "strcmp", "AAAA")
line = next((l for l in gdbout.splitlines() if "FLAG{" in l), "")
show("gdb", line.strip())
done(find_flag(line))
