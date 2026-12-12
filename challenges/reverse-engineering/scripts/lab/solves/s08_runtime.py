"""08 Dynamic analysis: stripped binary builds the expected value at runtime; break on memcmp and read it."""
from common import pub, sh, step, show, done, find_flag, gdb_arg_at_call

b = pub("08")
step("Stripped: no main symbol. strings shows nothing useful; the import list shows memcmp")
show("dynamic symbols", sh(f"objdump -T {b} | grep -o '\\(memcmp\\|strlen\\|fgets\\|puts\\|printf\\)' | sort -u").split())
step("Input must have the right length to reach memcmp: find the `cmp rax, N` after strlen")
asm = sh(f"objdump -d -M intel --no-show-raw-insn {b}")
import re
n = int(re.search(r"call +[0-9a-f]+ <strlen@plt>\n.*cmp +rax,(0x[0-9a-f]+)", asm).group(1), 16)
show("required length", n)
step("gdb: break on the program's call to memcmp (a plain `break memcmp` also stops inside the loader), print rsi")
gdbout = gdb_arg_at_call(b, "memcmp", "A" * n)
line = next((l for l in gdbout.splitlines() if "FLAG{" in l), gdbout[-300:])
show("gdb", line.strip())
done(find_flag(line))
