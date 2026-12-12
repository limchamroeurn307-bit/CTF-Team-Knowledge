#!/usr/bin/env bash
# 15 Symbolic execution: angr has no CLI, so this is the usual 8-line angr script run from the terminal.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=15; cd ../public/$N
python3 - <<'PY' 2>/dev/null | tee /tmp/r$N
import angr, logging
logging.getLogger("angr").setLevel(logging.ERROR)
p = angr.Project("crackme", auto_load_libs=False)
sm = p.factory.simulation_manager(p.factory.entry_state())
sm.explore(find=lambda s: b"Correct" in s.posix.dumps(1),
           avoid=lambda s: b"Nope" in s.posix.dumps(1) or b"Almost" in s.posix.dumps(1))
print(sm)
print(sm.found[0].posix.dumps(0).rstrip(b"\0").decode())
PY
./crackme <<< "$(grep -ao 'FLAG{[^}]*}' /tmp/r$N)"; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
