#!/usr/bin/env python3
"""32 HTTP REQUEST SMUGGLING (CL.TE) toy lab.

  front-end proxy  127.0.0.1:5003  - trusts Content-Length, blocks paths starting /admin,
                                     reuses ONE keep-alive connection to the back-end
  back-end server  127.0.0.1:5004  - prefers Transfer-Encoding: chunked (as RFC 7230 says)

The two disagree about where a request ends. That disagreement is the vulnerability.
INTENTIONALLY VULNERABLE, minimal, single-purpose. Do not reuse as a real proxy.
"""
import socket
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from flags import FLAGS  # noqa: E402

FRONT, BACK = 5003, 5004


def read_head(buf: bytes):
    """Split raw bytes into (head_lines, rest) at the first blank line, or None."""
    i = buf.find(b"\r\n\r\n")
    if i < 0:
        return None
    lines = buf[:i].decode("latin-1").split("\r\n")
    return lines, buf[i + 4:]


def headers_of(lines):
    h = {}
    for ln in lines[1:]:
        if ":" in ln:
            k, v = ln.split(":", 1)
            h[k.strip().lower()] = v.strip()
    return h


# ------------------------------ back-end ------------------------------
def backend_conn(conn: socket.socket):
    buf = b""
    while True:
        parsed = read_head(buf)
        while parsed is None:
            data = conn.recv(65536)
            if not data:
                return
            buf += data
            parsed = read_head(buf)
        lines, rest = parsed
        h = headers_of(lines)
        method, path, _ = lines[0].split(" ", 2)
        if h.get("transfer-encoding", "").lower() == "chunked":
            # read chunks until the 0-length chunk
            body = b""
            while True:
                while b"\r\n" not in rest:
                    rest += conn.recv(65536)
                size_line, rest = rest.split(b"\r\n", 1)
                size = int(size_line.strip() or b"0", 16)
                while len(rest) < size + 2:
                    rest += conn.recv(65536)
                body += rest[:size]
                rest = rest[size + 2:]
                if size == 0:
                    break
        else:
            n = int(h.get("content-length", "0"))
            while len(rest) < n:
                rest += conn.recv(65536)
            body, rest = rest[:n], rest[n:]
        buf = rest                                   # leftovers = start of the "next" request
        if path.startswith("/admin"):
            out = f"admin panel: {FLAGS['32']}\n"
        else:
            out = f"you requested {method} {path}\n"
        resp = (f"HTTP/1.1 200 OK\r\nContent-Length: {len(out)}\r\n"
                f"Connection: keep-alive\r\n\r\n{out}").encode()
        conn.sendall(resp)


def backend():
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("127.0.0.1", BACK))
    s.listen(16)
    while True:
        c, _ = s.accept()
        threading.Thread(target=backend_conn, args=(c,), daemon=True).start()


# ------------------------------ front-end ------------------------------
UPSTREAM_LOCK = threading.Lock()
UPSTREAM = {"sock": None, "buf": b""}


def upstream_roundtrip(raw: bytes) -> bytes:
    """Send raw bytes on the shared back-end connection; read exactly one response."""
    with UPSTREAM_LOCK:
        if UPSTREAM["sock"] is None:
            UPSTREAM["sock"] = socket.create_connection(("127.0.0.1", BACK))
        s = UPSTREAM["sock"]
        s.sendall(raw)
        buf = UPSTREAM["buf"]
        parsed = read_head(buf)
        while parsed is None:
            buf += s.recv(65536)
            parsed = read_head(buf)
        lines, rest = parsed
        n = int(headers_of(lines).get("content-length", "0"))
        while len(rest) < n:
            rest += s.recv(65536)
        UPSTREAM["buf"] = rest[n:]
        head = buf[: buf.find(b"\r\n\r\n") + 4]
        return head + rest[:n]


def front_conn(conn: socket.socket):
    buf = b""
    try:
        while True:
            parsed = read_head(buf)
            while parsed is None:
                data = conn.recv(65536)
                if not data:
                    return
                buf += data
                parsed = read_head(buf)
            lines, rest = parsed
            h = headers_of(lines)
            n = int(h.get("content-length", "0"))        # front-end uses CL only
            while len(rest) < n:
                rest += conn.recv(65536)
            body, buf = rest[:n], rest[n:]
            path = lines[0].split(" ")[1]
            if path.startswith("/admin"):
                msg = b"blocked by front-end\n"
                conn.sendall(b"HTTP/1.1 403 Forbidden\r\nContent-Length: %d\r\n\r\n%s" % (len(msg), msg))
                continue
            raw = ("\r\n".join(lines) + "\r\n\r\n").encode("latin-1") + body
            conn.sendall(upstream_roundtrip(raw))
    except (ConnectionError, OSError):
        return


def front():
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("127.0.0.1", FRONT))
    s.listen(16)
    while True:
        c, _ = s.accept()
        threading.Thread(target=front_conn, args=(c,), daemon=True).start()


if __name__ == "__main__":
    threading.Thread(target=backend, daemon=True).start()
    front()
