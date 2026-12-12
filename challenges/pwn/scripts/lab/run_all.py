#!/usr/bin/env python3
"""PWN lab: compile the vulnerable programs into public/NN/, run every exploit, check the flags.
    python3 run_all.py | python3 run_all.py 03 | python3 run_all.py --serve (build only, then practise)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "shared" / "scripts"))
from lab_runner import main  # noqa: E402

main(__file__, "PWN Lab")
