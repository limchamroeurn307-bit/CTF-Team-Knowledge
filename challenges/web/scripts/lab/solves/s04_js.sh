#!/usr/bin/env bash
# 04 JavaScript analysis from a Kali terminal: fetch the bundle, decode the reversed base64 with rev | base64 -d,
# rebuild the String.fromCharCode key with printf, send the header with curl.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
T=http://localhost:5000
js=$(curl -s $T | grep -oP '<script[^>]+src="\K[^"]+' | head -1)
curl -s "$T$js" > /tmp/wk/w04.js
grep -oP 'var _0x1a=\[\K[^\]]+' /tmp/wk/w04.js
enc=$(grep -oP 'var _0x1a=\["\K[^"]+' /tmp/wk/w04.js); hdr=$(grep -oP 'var _0x1a=\["[^"]+","\K[^"]+' /tmp/wk/w04.js)
endpoint=$(echo "$enc" | rev | base64 -d); echo "[*] endpoint: $endpoint, header: $hdr"
key=$(for c in $(grep -oP 'fromCharCode\(\K[\d,]+' /tmp/wk/w04.js | tr , ' '); do printf "\\x$(printf %x $c)"; done); echo "[*] key: $key"
curl -s -H "$hdr: $key" "$T$endpoint" | tee /tmp/wk/w04; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w04 | head -1)"
