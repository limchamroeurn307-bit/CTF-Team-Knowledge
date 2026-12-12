#!/usr/bin/env bash
# 05 Python bytecode from a Kali terminal: identify with file/xxd, dump with the team's pyc_dump.py
# (decompilers like pycdc/decompyle3 lag behind new Python versions), invert the check with a one-liner.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/05
file checker.pyc
xxd checker.pyc | head -1
T=../../../../../reverse-engineering/scripts/pyc_dump.py           # team script (same Python version as the .pyc)
python3 $T checker.pyc > /tmp/r05.txt; sed -n 1,4p /tmp/r05.txt
flag=$(python3 -c "
import marshal
code = marshal.loads(open('checker.pyc', 'rb').read()[16:])
target, key = [c for c in code.co_consts if isinstance(c, tuple)][:2]
print(''.join(chr(t ^ key[i % len(key)] ^ (i * 11 % 256)) for i, t in enumerate(target)))")
echo "[+] FLAG: $flag"
