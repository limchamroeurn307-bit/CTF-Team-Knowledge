"""07 Packed binary: UPX hides the code and strings. Identify the packer, unpack, then analyse normally."""
from common import pub, run, sh, step, show, done, find_flag, LAB

b = pub("07")
step("Signs of packing: few readable strings, high entropy, packer marker")
show("strings mentioning UPX", [s for s in sh(f"strings {b}").splitlines() if "UPX" in s][:3])
show("useful strings in the packed file", [s for s in sh(f"strings -n 8 {b}").splitlines() if "assword" in s] or "none")
step("Unpack with the packer itself (upx -d) into a copy")
out = LAB / "public" / "07" / "crackme.unpacked"
print("    " + sh(f"upx -d -q -o {out} {b} 2>&1 | tail -2").strip().replace("\n", "\n    "))
step("Now the strcmp argument (the password) is visible, as in type 01")
asm = sh(f"objdump -d -M intel --no-show-raw-insn {out} | grep -B6 'call.*<strcmp>' | grep -o 'lea .*# [0-9a-f]*'")
show("lea before strcmp", asm.strip())
cands = [s for s in sh(f"strings -n 12 {out}").splitlines() if " " not in s and s.isascii() and "_" in s and s.islower()]
for pw in cands:
    res = run(out, pw + "\n")
    if find_flag(res):
        show("password", pw)
        show("program output", res.strip())
        break
done(find_flag(res))
