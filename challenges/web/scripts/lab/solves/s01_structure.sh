#!/usr/bin/env bash
# 01 Website structure from a Kali terminal: whatweb fingerprint, robots.txt, then every Disallow path with curl.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
T=http://localhost:5000
whatweb -q --color=never $T | cut -c1-160
curl -s $T/robots.txt
for p in $(curl -s $T/robots.txt | awk -F': *' 'tolower($1)=="disallow"{print $2}'); do
  code=$(curl -s -o /tmp/wk/w01 -w '%{http_code}' "$T$p"); echo "$p -> $code"
  grep -ao 'FLAG{[^}]*}' /tmp/wk/w01 >> /tmp/wk/w01.flags || true
done
echo "[+] FLAG: $(head -1 /tmp/wk/w01.flags)"; rm -f /tmp/wk/w01.flags
