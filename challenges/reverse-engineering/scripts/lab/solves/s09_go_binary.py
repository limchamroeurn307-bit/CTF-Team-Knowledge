"""09 Go binary: symbols survive (main.*), strings have no NUL terminator, and string comparison goes through
runtime.memequal(a=RAX, b=RBX, len=RCX) (Go's register ABI). Break there with an input of the right length."""
from common import pub, sh, step, show, done, find_flag

b = pub("09")
show("file", sh(f"file -b {b}").split(",")[:2])
step("Go keeps function and variable names: look at main.*")
print("    " + sh(f"nm -S {b} | grep ' main\\.' ").replace("\n", "\n    ").rstrip())
n = int(sh(f"nm -S {b} | awk '$4==\"main.enc\"{{print $2}}'"), 16)
show("len(main.enc) = expected flag length", n)
step("Strings are stored back to back without NUL bytes, so `strings` shows them glued together")
show("strings | grep Correct", sh(f"strings -n 6 {b} | grep -o '.\\{{0,10\\}}Correct!.\\{{0,10\\}}' | head -1").strip())
step(f"gdb: break runtime.memequal when RCX (length) == {n}; RAX/RBX point at the two strings")
out = sh(f"cd {b.parent} && printf '%s\\n' {'A' * n} > /tmp/re09.in && gdb -q -batch -ex 'break runtime.memequal if $rcx == {n}' "
         f"-ex 'run < /tmp/re09.in' -ex 'x/s $rax' -ex 'x/s $rbx' {b} 2>&1")
print("    " + "\n    ".join(l for l in out.splitlines() if l.startswith("0x")))
flag = find_flag(out)
show("check", sh(f"echo '{flag}' | {b}").strip())
done(flag)
