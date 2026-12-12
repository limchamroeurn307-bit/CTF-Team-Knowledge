#!/usr/bin/env python3
"""Generate all public artifacts, start the oracle services, run every solve, check the flags.

    python3 run_all.py            # everything (writes RESULTS.md + results/sNN.txt)
    python3 run_all.py 02 41      # selected
    python3 run_all.py --kali-only  # only the Kali terminal solves (solves/*.sh)
    python3 run_all.py --serve    # practice: generate + start services, wait (Ctrl+C)
"""
import platform
import shutil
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


def generate():
    import gen_classical, gen_modern, gen_attacks  # noqa: E401
    pub = LAB / "public"
    if pub.exists():
        shutil.rmtree(pub)
    for mod in (gen_classical, gen_modern, gen_attacks):
        for nn, fn in mod.GENERATORS.items():
            fn(FLAGS[nn], pub / nn)
    print(f"generated public/ for {len(list(pub.iterdir()))} challenges")


def port_open(p):
    with socket.socket() as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", p)) == 0


sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "shared" / "scripts"))
from lab_runner import run_kali, kali_table  # noqa: E402


def main():
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    wanted = [a for a in sys.argv[1:] if not a.startswith("--")]
    generate()
    if port_open(6017):
        sys.exit("port 6017 in use: stop the old services first")
    srv = subprocess.Popen([sys.executable, "services.py"], cwd=LAB, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    rows, krows = [], []
    try:
        for _ in range(100):
            if port_open(6044):
                break
            time.sleep(0.2)
        print("services up")
        if "--serve" in sys.argv:
            print("practice mode: artifacts in public/NN/, services on 127.0.0.1:60NN. Ctrl+C to stop.")
            while True:
                time.sleep(3600)
        (LAB / "results").mkdir(exist_ok=True)
        kali_only = "--kali-only" in sys.argv
        for script in [] if kali_only else sorted((LAB / "solves").glob("s[0-9][0-9]_*.py")):
            nn = script.name[1:3]
            if wanted and nn not in wanted:
                continue
            t0 = time.time()
            try:
                p = subprocess.run([sys.executable, script.name], cwd=LAB / "solves", capture_output=True,
                                   text=True, timeout=300)
                out = p.stdout + (("\n[stderr]\n" + p.stderr) if p.stderr.strip() else "")
            except subprocess.TimeoutExpired:
                out = "[timeout]"
            (LAB / "results" / f"s{nn}.txt").write_text(out)
            ok = f"[+] FLAG: {FLAGS[nn]}" in out
            rows.append((nn, script.name, ok, time.time() - t0))
            print(f"{'PASS' if ok else 'FAIL'}  {script.name:30} {time.time() - t0:6.1f}s", flush=True)
        krows = run_kali(LAB, FLAGS, wanted)
    except KeyboardInterrupt:
        pass
    finally:
        srv.terminate()
        srv.wait(5)
    if rows and not wanted:
        passed = sum(r[2] for r in rows)
        lines = ["# Crypto Lab Verification Results", "",
                 f"- Run: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
                 f"- Python {platform.python_version()} on {platform.system()}",
                 f"- Result: **{passed}/{len(rows)} demos recovered their expected flag**", "",
                 "| # | Solve script | Result | Seconds | Output |", "|---|---|---|---|---|"]
        lines += [f"| {n} | `solves/{s}` | {'PASS' if ok else 'FAIL'} | {t:.1f} | [results/s{n}.txt](results/s{n}.txt) |"
                  for n, s, ok, t in rows]
        lines += kali_table(krows)
        (LAB / "RESULTS.md").write_text("\n".join(lines) + "\n")
        print(f"{passed}/{len(rows)} passed, kali {sum(r[2] for r in krows)}/{len(krows)}; wrote RESULTS.md")
    allrows = rows + krows
    return 0 if allrows and all(r[2] for r in allrows) else 1


if __name__ == "__main__":
    sys.exit(main())
