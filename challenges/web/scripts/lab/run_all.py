#!/usr/bin/env python3
"""Start every lab service, run every solve script, check each recovered the expected flag.

    python3 run_all.py            # all demos
    python3 run_all.py 08 27      # selected demos
    python3 run_all.py --serve    # practice mode: start every service and wait (Ctrl+C to stop)
    python3 run_all.py --kali-only  # only the Kali terminal solves (solves/sNN_*.sh)

Writes:
    results/sNN.txt   verbatim output of each Python solve; results/sNN_kali.txt of each terminal solve
    RESULTS.md        pass/fail table with date and environment
"""
import os
import platform
import signal
import socket
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB))
from flags import FLAGS  # noqa: E402

SERVICES = [
    ("victim app", [sys.executable, "app.py"], 5000, {}),
    ("attacker box", [sys.executable, "services/attacker.py"], 5001, {}),
    ("internal metadata", [sys.executable, "services/internal_metadata.py"], 5002, {}),
    ("smuggling front/back", [sys.executable, "services/smuggling.py"], 5003, {}),
    ("node pollution", ["node", "node/pollution.js"], 5005, {"FLAG31": FLAGS["31"]}),
    ("websocket", [sys.executable, "services/ws_server.py"], 5006, {}),
    ("php", ["php", "-d", "allow_url_include=1", "-S", "127.0.0.1:5007", "-t", "php",
             "php/router.php"], 5007, {}),
]


sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "shared" / "scripts"))
from lab_runner import run_kali, kali_table  # noqa: E402


def port_open(port):
    with socket.socket() as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) == 0


def main():
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))   # make `finally` stop the services
    wanted = [a for a in sys.argv[1:] if not a.startswith('--')]
    subprocess.run([sys.executable, "setup_lab.py"], cwd=LAB, check=True)
    procs = []
    try:
        for name, cmd, port, env in SERVICES:
            if port_open(port):
                sys.exit(f"port {port} already in use; stop the old lab first")
            procs.append(subprocess.Popen(cmd, cwd=LAB, env={**os.environ, **env},
                                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        for name, _, port, _ in SERVICES:
            for _ in range(50):
                if port_open(port):
                    break
                time.sleep(0.2)
            else:
                sys.exit(f"{name} did not start on {port}")
        print("all services up")
        if "--serve" in sys.argv:
            print("practice mode: victim http://localhost:5000 | attacker box http://localhost:5001 | "
                  "PHP http://localhost:5007 | Node http://localhost:5005 | ws://127.0.0.1:5006/chat | "
                  "smuggling front 127.0.0.1:5003\nCtrl+C to stop")
            try:
                while True:
                    time.sleep(3600)
            except KeyboardInterrupt:
                return 0

        rows = []
        (LAB / "results").mkdir(exist_ok=True)
        kali_only = "--kali-only" in sys.argv
        for script in [] if kali_only else sorted((LAB / "solves").glob("s[0-9][0-9]_*.py")):
            num = script.name[1:3]
            if wanted and num not in wanted:
                continue
            t0 = time.time()
            p = subprocess.run([sys.executable, script.name], cwd=LAB / "solves",
                               capture_output=True, text=True, timeout=120)
            out = p.stdout + (("\n[stderr]\n" + p.stderr) if p.stderr.strip() else "")
            (LAB / "results" / f"s{num}.txt").write_text(out)
            ok = f"[+] FLAG: {FLAGS[num]}" in p.stdout
            rows.append((num, script.name, ok, time.time() - t0))
            print(f"{'PASS' if ok else 'FAIL'}  {script.name:28} {time.time() - t0:5.1f}s")
        krows = run_kali(LAB, FLAGS, wanted)
    finally:
        for p in procs:
            p.terminate()
        for p in procs:
            try:
                p.wait(5)
            except subprocess.TimeoutExpired:
                p.kill()

    if not wanted and rows:
        passed = sum(r[2] for r in rows)
        lines = ["# Web Lab Verification Results", "",
                 f"- Run: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
                 f"- Python {platform.python_version()} on {platform.system()} {platform.release()}",
                 f"- Result: **{passed}/{len(rows)} demos recovered their expected flag**", "",
                 "| # | Solve script | Result | Seconds | Output |", "|---|---|---|---|---|"]
        lines += [f"| {n} | `solves/{s}` | {'PASS' if ok else 'FAIL'} | {t:.1f} | "
                  f"[results/s{n}.txt](results/s{n}.txt) |" for n, s, ok, t in rows]
        lines += kali_table(krows)
        (LAB / "RESULTS.md").write_text("\n".join(lines) + "\n")
        print(f"{passed}/{len(rows)} passed, kali {sum(r[2] for r in krows)}/{len(krows)}; wrote RESULTS.md")
    allrows = rows + krows
    return 0 if allrows and all(r[2] for r in allrows) else 1


if __name__ == "__main__":
    sys.exit(main())
