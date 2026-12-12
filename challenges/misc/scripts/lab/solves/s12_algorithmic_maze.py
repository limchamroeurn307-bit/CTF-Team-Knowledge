"""12 Algorithmic challenge: five random mazes, 3 seconds each. Shortest path in an unweighted grid = BFS."""
from collections import deque
from common import Conn, step, show, done, find_flag


def bfs(rows):
    start = next((y, x) for y, row in enumerate(rows) for x, c in enumerate(row) if c == "S")
    dist, q = {start: 0}, deque([start])
    while q:
        y, x = q.popleft()
        if rows[y][x] == "E":
            return dist[(y, x)]
        for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if rows[ny][nx] != "#" and (ny, nx) not in dist:
                dist[(ny, nx)] = dist[(y, x)] + 1; q.append((ny, nx))


c = Conn(61012)
show("banner", c.line())
last = ""
for i in range(5):
    assert c.line().startswith("MAZE")
    rows = []
    while (l := c.line()) != "END":
        rows.append(l)
    if i == 0:
        step("First maze (first 5 rows)")
        print("    " + "\n    ".join(rows[:5]))
    d = bfs(rows)
    print(f"    maze {i + 1}: {len(rows)}x{len(rows[0])}, shortest path {d}")
    c.f.read(len("length? "))
    c.send(str(d))
last = c.line()
show("server", last)
done(find_flag(last))
