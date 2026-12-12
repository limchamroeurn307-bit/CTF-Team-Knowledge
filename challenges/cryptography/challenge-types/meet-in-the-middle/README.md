# Meet-in-the-middle (double encryption)

> **Category:** Cryptography · Symmetric · **Difficulty:** Intermediate · **Owner:** P2 · **Lab demo:** `solves/s18_meet_in_the_middle.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Weak key derivation (PIN- and password-derived keys)](../weak-key-derivation/README.md) · [Known-plaintext attack (XOR with file headers)](../known-plaintext-attack/README.md)
> **Practice first:** exercise C18 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Encrypting twice with two independent keys (2DES, double AES with small keys) only doubles the work: meet in the middle instead of trying every pair.
- **Objective:** With one known plaintext/ciphertext pair, find k1 and k2 in about 2 × 2^k work instead of 2^2k.
- **Concepts:** Time–memory trade-off, lookup tables, known plaintext.
- **Typical difficulty:** Intermediate.

## Recognition

- `E_k2(E_k1(m))` with each key from a small space (16–28 bits).
- A known plaintext/ciphertext pair is given ('test vector', 'example message').
- Challenge mentions 2DES, double encryption, 'twice as secure'.

## Prerequisites

- Encrypt forward with k1, decrypt backward with k2: both meet at the same middle value.
- Dictionaries (hash maps) for O(1) lookup; memory = size of one key space.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Python + PyCryptodome | Build the forward table, scan backward | `mid = {E(k1, P): k1 for k1 in keys}` |
| openssl enc | Decrypt AES/DES with a recovered key from the terminal | `openssl enc -d -aes-256-cbc -K <hex> -iv <hex> -in ct.bin` |
| C | For 2^28+ keys per side, Python is too slow | `gcc -O3` loop with a hash table or sorted arrays |

### Scripts and automation

- `openssl enc -des-ecb … -provider legacy -provider default` decrypts DES on OpenSSL 3 (DES lives in the legacy provider)

## Solving workflow

1. Write down how each key is generated and the size of its space.
2. Forward: for every k1, store `E_k1(P) → k1`.
3. Backward: for every k2, compute `D_k2(C)` and look it up.
4. On a hit, verify with a second pair if you have one (false matches happen with small blocks), then decrypt the flag.

**If that fails:**
- Table doesn't fit in RAM → sort to disk, or split the k1 space into chunks.
- Three encryptions (3DES with independent keys): MITM gives 2^2k, still large.

## Worked example (verified in the local lab)

`known_pair.json` has one 8-byte plaintext/ciphertext block; `flag.enc` is 2DES with keys derived from two 16-bit seeds.

Challenge files (`public/18/`): `README.txt`, `flag.enc`, `known_pair.json`

<!-- BEGIN demo-code s18 -->
_File: `challenges/cryptography/scripts/lab/solves/s18_meet_in_the_middle.py`_

```python
"""18 Meet-in-the-middle on 2DES: encrypt the known plaintext under every k1, decrypt the known
ciphertext under every k2, and look for the same middle value: 2 x 2^16 work instead of 2^32."""
import hashlib
import json
from Crypto.Cipher import DES
from Crypto.Util.Padding import unpad
from common import pub, step, show, done, find_flag

kp = json.loads(pub("18", "known_pair.json"))
P, C = bytes.fromhex(kp["plaintext"]), bytes.fromhex(kp["ciphertext"])
key = lambda s: hashlib.sha256(s.to_bytes(2, "big")).digest()[:8]
step("Forward table: DES_k1(P) for all 65,536 seeds")
middle = {DES.new(key(s), DES.MODE_ECB).encrypt(P): s for s in range(65536)}
step("Backward: DES^-1_k2(C) for all seeds, look it up in the table")
for s2 in range(65536):
    m = DES.new(key(s2), DES.MODE_ECB).decrypt(C)
    if m in middle:
        s1 = middle[m]
        break
show("seeds", f"k1 seed {s1}, k2 seed {s2}")
ct = bytes.fromhex(pub("18", "flag.enc").strip())
pt = unpad(DES.new(key(s1), DES.MODE_ECB).decrypt(DES.new(key(s2), DES.MODE_ECB).decrypt(ct)), 8)
show("plaintext", pt)
done(find_flag(pt))
```
<!-- END demo-code s18 -->

Output of the verified run:

<!-- BEGIN demo-output s18 -->
```text
$ python3 solves/s18_meet_in_the_middle.py
[*] Forward table: DES_k1(P) for all 65,536 seeds
[*] Backward: DES^-1_k2(C) for all seeds, look it up in the table
    seeds: k1 seed 41804, k2 seed 47677
    plaintext: b'FLAG{meet_in_the_middle_halves_the_work}'
[+] FLAG: FLAG{meet_in_the_middle_halves_the_work}
```
<!-- END demo-output s18 -->

**Why it works:** 65,536 encryptions fill the table and at most 65,536 decryptions find the match, instead of 2^32 key pairs.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s18 -->
_File: `challenges/cryptography/scripts/lab/solves/s18_meet_in_the_middle.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 18 2DES meet-in-the-middle: the 2 x 65,536 table search needs a script (python3 heredoc),
# then openssl (legacy provider, DES is old) decrypts twice with the recovered keys.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
P=../public/18
read -r K1 K2 < <(python3 - "$P/known_pair.json" <<'PY'
import hashlib, json, sys
from Crypto.Cipher import DES
kp = json.load(open(sys.argv[1]))
P, C = bytes.fromhex(kp["plaintext"]), bytes.fromhex(kp["ciphertext"])
key = lambda s: hashlib.sha256(s.to_bytes(2, "big")).digest()[:8]
mid = {DES.new(key(s), DES.MODE_ECB).encrypt(P): s for s in range(65536)}       # forward half
s2 = next(s for s in range(65536) if DES.new(key(s), DES.MODE_ECB).decrypt(C) in mid)
s1 = mid[DES.new(key(s2), DES.MODE_ECB).decrypt(C)]
print(key(s1).hex(), key(s2).hex())
PY
)
echo "    k1 = $K1   k2 = $K2"
L="-provider legacy -provider default"
xxd -r -p $P/flag.enc | openssl enc -d -des-ecb -K "$K2" -nopad $L | openssl enc -d -des-ecb -K "$K1" $L | tee /tmp/c18.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/c18.txt | head -1)"
```
<!-- END demo-kali s18 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s18 -->
```text
$ bash solves/s18_meet_in_the_middle.sh
k1 = 9a3e4b4515a2503e   k2 = fb0e93d731271e2c
FLAG{meet_in_the_middle_halves_the_work}
[+] FLAG: FLAG{meet_in_the_middle_halves_the_work}
```
<!-- END demo-kali-output s18 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Decrypting in the wrong order (undo k2 first).
- Forgetting padding on the final decryption only.
- OpenSSL 3 refusing DES: add the legacy provider.

### Advanced techniques and variations

- Same idea for any two-stage cipher with small independent keys (even custom ones).
- Partial MITM / bicliques in research papers; rare in CTFs.

## Quick reference

| Clue / situation | First action |
|---|---|
| Double encryption, small keys, known pair | Forward table + backward lookup |
| DES fails in OpenSSL 3 | `-provider legacy -provider default` |
