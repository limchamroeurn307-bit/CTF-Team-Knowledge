"""10 Rust binary: demangle names (nm -C knows Rust's v0 scheme), find crackme::main, read the length check,
then break at main's own call to bcmp (the slice comparison) and read both buffers."""
import re
from common import pub, sh, step, show, done, find_flag, PIE_BASE

b = pub("10")
step("Demangled program functions (everything else is std/core)")
print("    " + sh(f"nm -C {b} | grep ' crackme::'").strip())
body = sh(f"objdump -d -M intel --no-show-raw-insn -C {b} | awk '/<crackme::main>:/,/^$/'")
cmps = re.findall(r"cmp +r[a-z]+,(0x[0-9a-f]+)", body)
n = int(max(set(cmps), key=cmps.count), 16)                 # the length constant is compared several times
call = int(re.search(r"^ *([0-9a-f]+):\s+call .*<bcmp", body, re.M).group(1), 16)
show("length compared with", n)
show("bcmp call inside crackme::main at offset", hex(call))
show("wrong length", sh(f"echo AAAA | {b}").strip())
step(f"gdb: break *{hex(PIE_BASE + call)} (PIE base under gdb + offset), print both arguments")
out = sh(f"printf '%s\\n' {'A' * n} > /tmp/re10.in && gdb -q -batch -ex 'break *{hex(PIE_BASE + call)}' -ex 'run < /tmp/re10.in' "
         f"-ex 'x/s $rdi' -ex 'x/s $rsi' {b} 2>&1")
print("    " + "\n    ".join(l for l in out.splitlines() if l.startswith("0x")))
flag = find_flag(out)
show("check", sh(f"echo '{flag}' | {b}").strip())
done(flag)
