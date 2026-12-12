#!/usr/bin/env bash
# 16 Weak key derivation on Kali: key = SHA-256(PIN), so loop over all 10,000 PINs with sha256sum + openssl.
# openssl exits non-zero on bad PKCS#7 padding, which rejects almost every wrong key; grep confirms the rest.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
F=$(cat ../public/16/flag.enc); IV=${F:0:32}; CT=${F:32}
printf %s "$CT" | xxd -r -p > /tmp/c16.bin
for pin in $(seq -w 0000 9999); do
  key=$(printf %s "$pin" | sha256sum | cut -d' ' -f1)
  if out=$(openssl enc -d -aes-256-cbc -K "$key" -iv "$IV" -in /tmp/c16.bin 2>/dev/null) && [[ $out == *FLAG{* ]]; then
    echo "    PIN $pin -> $out"; break
  fi
done
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' <<< "$out" | head -1)"
