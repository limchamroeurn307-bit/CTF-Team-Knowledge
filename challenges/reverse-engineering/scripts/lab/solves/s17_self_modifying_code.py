"""17 Self-modifying code: check() is encrypted in the file. Let the program decrypt it, stop at main's call to
check (gdb), dump the decrypted bytes, disassemble with capstone and read the immediate bytes it stores."""
import re
from capstone import Cs, CS_ARCH_X86, CS_MODE_64
from common import pub, sh, step, show, done, find_flag

b = pub("17")
show("check() in the file (garbage)", " | ".join(sh(f"objdump -d -M intel --no-show-raw-insn -j secret {b} | sed -n '8,10p'").split("\n")[:3]))
call = re.search(r"^ *([0-9a-f]+):\s+call +[0-9a-f]+ <check>", sh(f"objdump -d --no-show-raw-insn {b}"), re.M).group(1)
start = int(sh(f"nm {b} | awk '$3==\"__start_secret\"{{print $1}}'"), 16)
stop = int(sh(f"nm {b} | awk '$3==\"__stop_secret\"{{print $1}}'"), 16)
step(f"gdb: break at main's call to check (0x{call}) and dump {hex(start)}..{hex(stop)}")
sh(f"cd {b.parent} && echo x | gdb -q -batch -ex 'break *0x{call}' -ex run -ex 'dump binary memory /tmp/re17.bin {start} {stop}' {b}")
code = open("/tmp/re17.bin", "rb").read()
md = Cs(CS_ARCH_X86, CS_MODE_64)
ins = list(md.disasm(code, start))
for i in [x for x in ins if x.mnemonic == "mov" and "byte ptr" in x.op_str][:4]:
    print(f"    {i.address:#x}: {i.mnemonic} {i.op_str}")
flag = "".join(chr(int(m.group(1), 16)) for i in ins if i.mnemonic == "mov" and (m := re.search(r"byte ptr \[rbp - 0x[0-9a-f]+\], (0x[0-9a-f]+)", i.op_str)))
show("stored bytes", flag)
show("check", sh(f"echo '{flag}' | {b}").strip())
done(find_flag(flag))
