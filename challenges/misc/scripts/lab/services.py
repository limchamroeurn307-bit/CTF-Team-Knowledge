"""Local TCP services for misc challenges 04 (fast arithmetic) and 06 (Python jail). 127.0.0.1 only."""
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


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def serve():
    (LAB / "public" / "06" / "flag.txt").write_text(FLAGS["06"] + "\n")
    for port, h in ((61004, Arith), (61006, Jail)):
        s = Server(("127.0.0.1", port), h)
        threading.Thread(target=s.serve_forever, daemon=True).start()
    while True:
        time.sleep(3600)


def start(pub):
    p = subprocess.Popen([sys.executable, str(LAB / "services.py")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    import socket
    for _ in range(50):
        try:
            socket.create_connection(("127.0.0.1", 61006), timeout=0.2).close()
            break
        except OSError:
            time.sleep(0.1)
    return [p]


if __name__ == "__main__":
    serve()
