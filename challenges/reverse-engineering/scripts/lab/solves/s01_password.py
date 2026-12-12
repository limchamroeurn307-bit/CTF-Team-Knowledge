"""01 Static strings: the password is stored in plain text; strings + the strcmp reference reveal it."""
from common import pub, run, sh, step, show, done, find_flag

b = pub("01")
step("Look at printable strings near the prompts (strings -n 6)")
cands = [s for s in sh(f"strings -n 6 {b}").splitlines() if not s.startswith((".", "_", "GCC", "GLIBC")) and " " not in s]
show("candidate strings", cands[:15])
step("Disassembly: the string compared by strcmp is the password")
asm = sh(f"objdump -d -M intel --no-show-raw-insn {b} | grep -B4 'call.*<strcmp@plt>'")
print("    " + "\n    ".join(asm.strip().splitlines()))
for pw in cands:
    out = run(b, pw + "\n")
    if find_flag(out):
        show("password", pw)
        show("program output", out)
        break
done(find_flag(out))
