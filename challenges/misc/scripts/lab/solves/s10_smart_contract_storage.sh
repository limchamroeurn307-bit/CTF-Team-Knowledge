#!/usr/bin/env bash
# 10 Contract storage from a Kali terminal: jq reads the eth_getStorageAt dump, bash decodes the string header,
# python computes keccak256 (foundry's `cast keccak` / `cast storage` do this against a live node; not installed).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=10; J=../public/$N/storage_dump.json
grep '// slot' ../public/$N/Vault.sol
jq -r '.storage | to_entries[] | "\(.key) \(.value)"' $J | cut -c1-90
hdr=$(jq -r '.storage["0x2"]' $J); len=$(( ($hdr - 1) / 2 )); echo "[*] slot 2 = $(( hdr )) -> long string, $len bytes"
base=$(python3 -c "from Crypto.Hash import keccak; print(keccak.new(digest_bits=256, data=(2).to_bytes(32, 'big')).hexdigest())")
echo "[*] data starts at keccak256(slot 2) = 0x$base"
for i in $(seq 0 $(( (len - 1) / 32 ))); do
  slot=$(python3 -c "print(hex(0x$base + $i))"); jq -r --arg s "$slot" '.storage[$s]' $J | cut -c3- | xxd -r -p
done | head -c $len | tee /tmp/m$N; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/m$N | head -1)"
