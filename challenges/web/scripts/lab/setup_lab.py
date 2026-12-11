#!/usr/bin/env python3
"""Create the lab's data files (secret files, download folder, the exposed git repo).

Idempotent: safe to run repeatedly. run_all.py calls it automatically.
"""
import shutil
import subprocess
from pathlib import Path

from flags import FLAGS

LAB = Path(__file__).resolve().parent


def write(p: Path, text: str):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


def main():
    sec = LAB / "secret"
    write(sec / "flag.txt", FLAGS["20"] + "\n")                  # command injection
    write(sec / "ssti_flag.txt", FLAGS["21"] + "\n")
    write(sec / "xxe_flag.txt", FLAGS["22"] + "\n")
    write(sec / "deser_flag.txt", FLAGS["23"] + "\n")
    write(sec / "traversal_flag.txt", FLAGS["18"] + "\n")
    write(LAB / "data" / "downloads" / "report.txt", "Q3 report: all good.\n")

    # PHP lab: config.php holds a secret that only php://filter can reveal
    php = LAB / "php"
    write(php / "config.php", f"<?php\n$db_pass = '{FLAGS['16']}';\n")
    write(php / "rfi_flag.txt", FLAGS["17"] + "\n")
    write(php / "upload_flag.txt", FLAGS["19"] + "\n")
    (php / "uploads").mkdir(exist_ok=True)
    for f in (php / "uploads").iterdir():
        f.unlink()

    # 41: deployment folder that is ALSO a git repo with a secret in its history
    dep = LAB / "data" / "deploy"
    if dep.exists():
        shutil.rmtree(dep)
    dep.mkdir(parents=True)
    git = lambda *a: subprocess.run(["git", *a], cwd=dep, check=True,  # noqa: E731
                                    capture_output=True)
    git("init", "-q", "-b", "main")
    git("config", "user.email", "dev@lab.test")
    git("config", "user.name", "dev")
    write(dep / "index.html", "<h1>Deployed site</h1>\n")
    write(dep / "settings.py", f"DEBUG = False\nAPI_KEY = '{FLAGS['41']}'\n")
    git("add", ".")
    git("commit", "-q", "-m", "initial deploy")
    write(dep / "settings.py", "DEBUG = False\nimport os\nAPI_KEY = os.environ['API_KEY']\n")
    git("add", ".")
    git("commit", "-q", "-m", "move API key to environment")
    git("gc", "-q", "--prune=now")      # packs objects, like a real long-lived repo
    git("update-server-info")           # writes objects/info/packs (as "dumb HTTP" hosting does)
    print("lab data ready")


if __name__ == "__main__":
    main()
