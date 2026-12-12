#!/usr/bin/env bash
# 12 Obfuscated JavaScript from a Kali terminal: replace eval with console.log (a hook) so node prints the
# hidden stage instead of running it; then invert its check with a few lines of node.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=12; cd ../public/$N
node -e "globalThis.eval = s => console.log(s); try { require('./checker.js') } catch (e) {}" > /tmp/stage2.js
cat /tmp/stage2.js
node -e "
const src = require('fs').readFileSync('/tmp/stage2.js', 'utf8');
const k = JSON.parse(src.match(/const k = (\[[^\]]*\])/)[1]);
const t = Buffer.from(src.match(/const t = \"([0-9a-f]+)\"/)[1], 'hex');
console.log([...t].map((b, i) => String.fromCharCode(b ^ k[i % k.length] ^ i)).join(''));" | tee /tmp/r$N
node checker.js "$(cat /tmp/r$N)"
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
