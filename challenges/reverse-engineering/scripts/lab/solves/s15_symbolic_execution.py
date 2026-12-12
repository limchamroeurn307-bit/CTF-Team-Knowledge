"""15 Symbolic execution with angr: stdin is symbolic; explore until the output contains 'Correct',
avoid every path that prints 'Nope'/'Almost', then ask the solver for the input."""
import logging
import angr
from common import pub, sh, step, show, done, find_flag

logging.getLogger("angr").setLevel(logging.ERROR)
b = pub("15")
show("checks in main", sh(f"objdump -d {b} | awk '/<main>:/,/^$/' | grep -c 'call.*<puts@plt>'").strip() + " puts calls (one per failure branch)")
p = angr.Project(str(b), auto_load_libs=False)
sm = p.factory.simulation_manager(p.factory.entry_state())
step("explore(find='Correct' in stdout, avoid='Nope'/'Almost')")
sm.explore(find=lambda s: b"Correct" in s.posix.dumps(1), avoid=lambda s: b"Nope" in s.posix.dumps(1) or b"Almost" in s.posix.dumps(1))
show("simulation manager", sm)
inp = sm.found[0].posix.dumps(0)
show("solved stdin", inp.rstrip(b"\0"))
flag = find_flag(inp)
show("check", sh(f"echo '{flag}' | {b}").strip())
done(flag)
