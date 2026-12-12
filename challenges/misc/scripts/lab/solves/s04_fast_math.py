"""04 Programming challenge: a service asks 30 timed questions -> parse each line and answer with a script."""
import re
from common import Conn, step, show, done, find_flag

c = Conn(61004)
show("banner", c.line())
step("Loop: read the question, compute with integer arithmetic (no eval on untrusted input), reply")
for _ in range(30):
    q = c.line()
    a, op, b = re.match(r"Q\d+: (\d+) ([+*-]) (\d+) = \?", q).groups()
    a, b = int(a), int(b)
    ans = a + b if op == "+" else a - b if op == "-" else a * b
    c.send(str(ans))
show("last question", q)
end = c.line()
show("server", end)
done(find_flag(end))
