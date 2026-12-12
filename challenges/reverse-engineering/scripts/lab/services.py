"""Local TCP service for RE challenge 18 (custom binary protocol). 127.0.0.1 only.

    python3 services.py      # run in the foreground (run_all.py --serve starts it for you)
"""
import socketserver
import subprocess
import sys
import time
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB))
from flags import FLAGS  # noqa: E402

PORT = 62018


def packet(ptype, text):
    data = text.encode()
    return bytes([0xC7, ptype, len(data) >> 8, len(data) & 0xFF]) + bytes(b ^ 0x5A for b in data) + bytes([sum(data) & 0xFF])


class Device(socketserver.StreamRequestHandler):
    def handle(self):
        while True:
            head = self.rfile.read(4)
            if len(head) < 4:
                return
            if head[0] != 0xC7:
                self.wfile.write(packet(0xEE, "bad magic")); return
            n = (head[2] << 8) | head[3]
            body = self.rfile.read(n + 1)
            if len(body) < n + 1:
                return
            payload = bytes(b ^ 0x5A for b in body[:n])
            if sum(payload) & 0xFF != body[n]:
                self.wfile.write(packet(0xEE, "bad checksum")); continue
            t = head[1]
            if t == 1:
                reply = "HELLO " + payload.decode(errors="replace") + ", this is RT-LAB1 fw 1.0.7"
            elif t == 2:
                reply = "uptime 4 days, 3 clients"
            elif t == 3:
                reply = FLAGS["18"] if payload == b"getflag" else "admin: unknown command"
            else:
                reply = "unknown packet type"
            self.wfile.write(packet(t, reply))


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def serve():
    with Server(("127.0.0.1", PORT), Device) as s:
        s.serve_forever()


def start(pub):
    p = subprocess.Popen([sys.executable, str(LAB / "services.py")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    import socket
    for _ in range(50):
        try:
            socket.create_connection(("127.0.0.1", PORT), timeout=0.2).close()
            break
        except OSError:
            time.sleep(0.1)
    return [p]


if __name__ == "__main__":
    serve()
