"""04 Constraint solving: turn every `if (... != value) return 0;` into a z3 equation and solve."""
import re
from common import pub, run, step, show, done, find_flag
from z3 import BitVec, Solver, sat

src = pub("04", "04_constraints.c").read_text()       # in a real challenge: copy these lines from the decompiler
checks = re.findall(r"if \((.+?) != (\d+)\) return 0;", src)
n = int(re.search(r"strlen\(in\) != (\d+)", src).group(1))
show("constraints", len(checks))
show("first one", f"{checks[0][0]} == {checks[0][1]}")
s = [BitVec(f"s{i}", 16) for i in range(n)]            # 16 bits so sums/products don't wrap
solver = Solver()
for c in s:
    solver.add(c >= 32, c <= 126)                      # printable characters
for expr, val in checks:
    solver.add(eval(re.sub(r"s\[(\d+)\]", r"s[\1]", expr)) == int(val))
step("Solve")
assert solver.check() == sat
m = solver.model()
flag = "".join(chr(m[c].as_long()) for c in s)
show("solution", flag)
show("crackme says", run(pub("04"), flag + "\n").strip())
done(find_flag(flag))
