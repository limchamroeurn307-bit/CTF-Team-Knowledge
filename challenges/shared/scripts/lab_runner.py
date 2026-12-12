#!/usr/bin/env python3
"""Shared runner for the category practice labs (challenges/<category>/scripts/lab/).

A lab folder contains:
  flags.py    FLAGS = {"01": "FLAG{...}", ...}      fake flags only
  build.py    GENERATORS = {"01": fn(flag, outdir: Path), ...}  writes the challenge files to public/NN/
  services.py (optional) start(): starts local services on 127.0.0.1, returns a list of Popen objects
  solves/sNN_<type>.py   reference solution; prints "[+] FLAG: ..." when it works
  run_all.py  two lines:  from lab_runner import main;  main(__file__, "<Title>")

    python3 run_all.py            build everything, run every solve, write results/sNN.txt + RESULTS.md
    python3 run_all.py 03 07      only these (RESULTS.md is not rewritten)
    python3 run_all.py --serve    build + start services, then wait: practise on public/NN/ (Ctrl+C)
"""
import importlib
import platform
import shutil
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


def main(run_all_file, title):
    lab = Path(run_all_file).resolve().parent
    sys.path.insert(0, str(lab))
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    flags = importlib.import_module("flags").FLAGS
    build = importlib.import_module("build")
    wanted = [a for a in sys.argv[1:] if not a.startswith("--")]

    pub = lab / "public"
    if pub.exists():
        shutil.rmtree(pub)
    for nn, fn in sorted(build.GENERATORS.items()):
        out = pub / nn
        out.mkdir(parents=True)
        fn(flags[nn], out)
    print(f"built public/ for {len(build.GENERATORS)} challenges")

    procs = []
    if (lab / "services.py").exists():
        procs = importlib.import_module("services").start(pub)
        print("services up")
    rows = []
    try:
        if "--serve" in sys.argv:
            print("practice mode: challenge files in public/NN/. Ctrl+C to stop.")
            while True:
                time.sleep(3600)
        (lab / "results").mkdir(exist_ok=True)
        for script in sorted((lab / "solves").glob("s[0-9][0-9]_*.py")):
            nn = script.name[1:3]
            if wanted and nn not in wanted:
                continue
            t0 = time.time()
            try:
                p = subprocess.run([sys.executable, script.name], cwd=lab / "solves", capture_output=True,
                                   text=True, timeout=300)
                out = p.stdout + (("\n[stderr]\n" + p.stderr) if p.stderr.strip() else "")
            except subprocess.TimeoutExpired:
                out = "[timeout]"
            (lab / "results" / f"s{nn}.txt").write_text(out)
            ok = f"[+] FLAG: {flags[nn]}" in out
            rows.append((nn, script.name, ok, time.time() - t0))
            print(f"{'PASS' if ok else 'FAIL'}  {script.name:34} {time.time() - t0:6.1f}s", flush=True)
    except KeyboardInterrupt:
        pass
    finally:
        for p in procs:
            p.terminate()
    if rows and not wanted:
        passed = sum(r[2] for r in rows)
        lines = [f"# {title} Verification Results", "",
                 f"- Run: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
                 f"- Python {platform.python_version()} on {platform.system()} {platform.machine()}",
                 f"- Result: **{passed}/{len(rows)} demos recovered their expected flag**", "",
                 "| # | Solve script | Result | Seconds | Output |", "|---|---|---|---|---|"]
        lines += [f"| {n} | `solves/{s}` | {'PASS' if ok else 'FAIL'} | {t:.1f} | [results/s{n}.txt](results/s{n}.txt) |"
                  for n, s, ok, t in rows]
        (lab / "RESULTS.md").write_text("\n".join(lines) + "\n")
        print(f"{passed}/{len(rows)} passed; wrote RESULTS.md")
    sys.exit(0 if rows and all(r[2] for r in rows) else 1)
