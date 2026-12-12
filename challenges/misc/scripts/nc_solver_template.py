#!/usr/bin/env python3
"""nc_solver_template.py - print a socket script skeleton for "answer N questions fast" services.

    python3 nc_solver_template.py HOST PORT > solve.py
    python3 solve.py

The skeleton reads lines until a question pattern matches, computes the answer in a function you
fill in, replies, and prints anything that looks like a flag. Standard library only (pwntools'
`remote()` works the same way if you prefer it).
"""
import sys

T = '''#!/usr/bin/env python3
import re
import socket

HOST, PORT = {host!r}, {port}
QUESTION = re.compile(r"(-?\\d+) ([+*/-]) (-?\\d+)")     # TODO: adapt to the service's format


def answer(m):
    a, op, b = int(m.group(1)), m.group(2), int(m.group(3))
    return {{"+": a + b, "-": a - b, "*": a * b, "/": a // b}}[op]   # never eval() server text


s = socket.create_connection((HOST, PORT))
f = s.makefile("rwb", buffering=0)
while True:
    line = f.readline().decode(errors="replace")
    if not line:
        break
    print("<", line.rstrip())
    flag = re.search(r"[A-Za-z0-9_]{{2,10}}\\{{[^}}]+\\}}", line)
    if flag:
        print("FLAG:", flag.group(0))
        break
    m = QUESTION.search(line)
    if m:
        f.write(f"{{answer(m)}}\\n".encode())
'''

if len(sys.argv) != 3:
    sys.exit(__doc__)
print(T.format(host=sys.argv[1], port=int(sys.argv[2])), end="")
