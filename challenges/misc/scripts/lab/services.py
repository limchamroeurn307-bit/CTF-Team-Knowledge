"""Local TCP services for misc challenges 04 (fast arithmetic), 06 (Python jail) and 12 (mazes). 127.0.0.1 only."""
import random
import socketserver
import subprocess
import sys
import threading
import time
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB))
from flags import FLAGS  # noqa: E402

BLOCK = ["import", "open", "exec", "eval", "os", "system", "flag"]


class Arith(socketserver.StreamRequestHandler):
    def handle(self):
        r = random.Random()
        self.wfile.write(b"Answer 30 questions. You have 2 seconds for each.\n")
        for i in range(30):
            a, b, op = r.randrange(100, 10**6), r.randrange(2, 9999), r.choice("+-*")
            want = eval(f"{a}{op}{b}")
            self.wfile.write(f"Q{i + 1}: {a} {op} {b} = ?\n".encode())
            t = time.time()
            line = self.rfile.readline().strip()
            if time.time() - t > 2 or line != str(want).encode():
                self.wfile.write(b"Too slow or wrong. Bye.\n")
                return
        self.wfile.write(f"Well done: {FLAGS['04']}\n".encode())


class Jail(socketserver.StreamRequestHandler):
    def handle(self):
        self.wfile.write(b"calc> ")
        expr = self.rfile.readline().decode(errors="replace").strip()[:400]
        bad = [w for w in BLOCK if w in expr.lower()]
        if bad:
            self.wfile.write(f"Blocked: {bad}\n".encode())
            return
        # evaluate in a child process whose cwd holds flag.txt; no builtins available
        code = f"print(eval({expr!r}, {{'__builtins__': {{}}}}, {{}}))"
        p = subprocess.run([sys.executable, "-c", code], cwd=LAB / "public" / "06", capture_output=True, text=True, timeout=5)
        self.wfile.write(((p.stdout or "") + (p.stderr.splitlines()[-1] + "\n" if p.stderr else "")).encode())


def maze(r, n=31):
    """Random perfect maze (DFS) on an n x n grid of walls '#' and floors ' ', S top-left, E bottom-right."""
    g = [["#"] * n for _ in range(n)]
    stack = [(1, 1)]; g[1][1] = " "
    while stack:
        y, x = stack[-1]
        nb = [(y + dy, x + dx, dy, dx) for dy, dx in ((0, 2), (2, 0), (0, -2), (-2, 0)) if 0 < y + dy < n - 1 and 0 < x + dx < n - 1 and g[y + dy][x + dx] == "#"]
        if not nb:
            stack.pop(); continue
        ny, nx, dy, dx = r.choice(nb)
        g[y + dy // 2][x + dx // 2] = " "; g[ny][nx] = " "; stack.append((ny, nx))
    for _ in range(n):                                   # open a few extra walls so there are several routes
        y, x = r.randrange(1, n - 1), r.randrange(1, n - 1)
        if (y + x) % 2 == 1:
            g[y][x] = " "
    g[1][1], g[n - 2][n - 2] = "S", "E"
    return ["".join(row) for row in g]


def bfs(rows):
    from collections import deque
    start = next((y, x) for y, row in enumerate(rows) for x, c in enumerate(row) if c == "S")
    dist = {start: 0}; q = deque([start])
    while q:
        y, x = q.popleft()
        if rows[y][x] == "E":
            return dist[(y, x)]
        for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if rows[ny][nx] != "#" and (ny, nx) not in dist:
                dist[(ny, nx)] = dist[(y, x)] + 1; q.append((ny, nx))


class Maze(socketserver.StreamRequestHandler):
    def handle(self):
        r = random.Random()
        self.wfile.write(b"Five mazes. Send the length of the shortest path from S to E. 3 seconds each.\n")
        for i in range(5):
            rows = maze(r)
            self.wfile.write(f"MAZE {i + 1}\n".encode() + "\n".join(rows).encode() + b"\nEND\nlength? ")
            t = time.time()
            line = self.rfile.readline().strip()
            if time.time() - t > 3 or line != str(bfs(rows)).encode():
                self.wfile.write(b"Wrong or too slow.\n"); return
        self.wfile.write(f"You found every way out: {FLAGS['12']}\n".encode())


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def serve():
    (LAB / "public" / "06" / "flag.txt").write_text(FLAGS["06"] + "\n")
    for port, h in ((61004, Arith), (61006, Jail), (61012, Maze)):
        s = Server(("127.0.0.1", port), h)
        threading.Thread(target=s.serve_forever, daemon=True).start()
    while True:
        time.sleep(3600)


def start(pub):
    p = subprocess.Popen([sys.executable, str(LAB / "services.py")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    import socket
    for _ in range(50):
        try:
            socket.create_connection(("127.0.0.1", 61012), timeout=0.2).close()      # the last port bound
            break
        except OSError:
            time.sleep(0.1)
    return [p]


if __name__ == "__main__":
    serve()
