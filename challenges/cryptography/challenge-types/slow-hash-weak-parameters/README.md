# PBKDF2 and slow hashes with weak parameters

> **Category:** Cryptography · Hashes · **Difficulty:** Beginner → Intermediate · **Owner:** P2 · **Lab demo:** `solves/s26_pbkdf2_crack.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Password hashes: wordlists and rules](../password-cracking-rules/README.md) · [Weak key derivation (PIN- and password-derived keys)](../weak-key-derivation/README.md)
> **Practice first:** exercise C26 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Slow KDFs (PBKDF2, bcrypt, scrypt) make each guess expensive, but a low iteration count plus a predictable password policy still falls to a focused list.
- **Objective:** Parse the stored hash format, build a small candidate list from the policy and crack it.
- **Concepts:** Iterations, salt, hash formats (Django, Werkzeug, crypt), cost estimation.
- **Typical difficulty:** Beginner → Intermediate.

## Recognition

- Strings like `pbkdf2_sha256$1000$salt$hash`, `$2b$04$…` (bcrypt), `pbkdf2:sha256:600000$…` (Werkzeug).
- A database dump from a web app.
- Iteration count far below current defaults (modern frameworks use hundreds of thousands).

## Prerequisites

- Cost = candidates × iterations: estimate before starting.
- Formats differ in encoding: Django stores the digest in base64; some challenges give hex.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| hashcat | Mode 10000 = Django PBKDF2-SHA256, 3200 = bcrypt, 10900 = PBKDF2-SHA256 generic | `hashcat -m 10000 h.txt cands.txt` |
| John the Ripper | Auto-detects many web formats | `john --format=django h.txt` |
| Python hashlib | Exact reproduction when the format is unusual | `hashlib.pbkdf2_hmac('sha256', pw, salt, it)` |
| awk | Generate word+year candidates | `awk '{for(y=1950;y<=2026;y++) print $0 y}' w.txt` |

### Scripts and automation

- `challenges/shared/scripts/hash_identifier.py <hash>` (suggests the hash type and the hashcat mode)

## Solving workflow

1. Split the hash into algorithm, iterations, salt, digest.
2. Convert to the cracker's format (hashcat 10000 wants the base64 digest).
3. Generate candidates from the policy, not a huge generic list.
4. Crack; use the password as the key/login.

**If that fails:**
- High iterations: shrink the candidate list further (known name, known year range).
- bcrypt with cost ≥ 10: only tiny lists are feasible on CPU.

## Worked example (verified in the local lab)

`hash.txt` is a Django-style PBKDF2 hash (1,000 iterations, hex digest); users append a year (1950–2026) to a dictionary word.

Challenge files (`public/26/`): `README.txt`, `flag.enc`, `hash.txt`, `wordlist.txt`

<!-- BEGIN demo-code s26 -->
_File: `challenges/cryptography/scripts/lab/solves/s26_pbkdf2_crack.py`_

```python
"""26 Slow hash, weak parameters: PBKDF2 with 1,000 iterations and a word+year policy is crackable."""
import hashlib
import time
from common import pub, step, show, done, try_key

algo, it, salt, h = pub("26", "hash.txt").strip().split("$")
show("format", f"{algo}, {it} iterations, salt {salt}")
words = pub("26", "wordlist.txt").split()
step(f"{len(words)} words x years 1950-2026 = {len(words) * 77} PBKDF2 computations")
t0 = time.time()
pw = next((cand for w in words for y in range(1950, 2027)
           if hashlib.pbkdf2_hmac("sha256", (cand := f"{w}{y}").encode(), salt.encode(), int(it)).hex() == h), None)
show("password", f"{pw} ({time.time() - t0:.1f}s)")
done(try_key(hashlib.sha256(pw.encode()).digest(), bytes.fromhex(pub("26", "flag.enc").strip())))
```
<!-- END demo-code s26 -->

Output of the verified run:

<!-- BEGIN demo-output s26 -->
```text
$ python3 solves/s26_pbkdf2_crack.py
format: pbkdf2_sha256, 1000 iterations, salt ab7eed766272787b
[*] 36 words x years 1950-2026 = 2772 PBKDF2 computations
    password: falcon1999 (0.3s)
[+] FLAG: FLAG{low_iterations_crack_fast}
```
<!-- END demo-output s26 -->

**Why it works:** 2,772 candidates × 1,000 iterations is under 3 million HMAC operations: a few seconds.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s26 -->
_File: `challenges/cryptography/scripts/lab/solves/s26_pbkdf2_crack.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 26 Django PBKDF2 with hashcat (-m 10000). Hashcat wants the digest in base64, the leak has hex: convert it.
# Candidates = every word + every year 1950-2026 (awk builds the list).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
P=../public/26
IFS='$' read -r algo it salt hex < $P/hash.txt
echo "    $algo, $it iterations, salt $salt"
echo "$algo\$$it\$$salt\$$(xxd -r -p <<< "$hex" | base64 -w0)" > /tmp/h26.txt
awk '{for (y = 1950; y <= 2026; y++) print $0 y}' $P/wordlist.txt > /tmp/w26.txt
echo "    $(wc -l < /tmp/w26.txt) candidates"
rm -f /tmp/c26.pot
hashcat -m 10000 -a 0 /tmp/h26.txt /tmp/w26.txt --potfile-path /tmp/c26.pot --quiet --force >/dev/null 2>&1 || true
pw=$(awk -F: '{print $NF}' /tmp/c26.pot)
echo "    password: $pw"
dec() { printf %s "${2:32}" | xxd -r -p | openssl enc -d -aes-256-cbc -K "$1" -iv "${2:0:32}"; }   # key hex, IV||CT hex
dec "$(printf %s "$pw" | sha256sum | cut -d' ' -f1)" "$(cat $P/flag.enc)" | tee /tmp/c26.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/c26.txt | head -1)"
```
<!-- END demo-kali s26 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s26 -->
```text
$ bash solves/s26_pbkdf2_crack.sh
pbkdf2_sha256, 1000 iterations, salt ab7eed766272787b
    2772 candidates
    password: falcon1999
FLAG{low_iterations_crack_fast}
[+] FLAG: FLAG{low_iterations_crack_fast}
```
<!-- END demo-kali-output s26 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Feeding hex where base64 is expected (hashcat: *Token encoding exception*).
- Using the salt as hex bytes when the app uses the salt string.

### Advanced techniques and variations

- GPU cracking for larger lists; `--status` to check speed before committing.
- Pepper or extra secrets in the app config: look for them in source leaks.

## Quick reference

| Clue / situation | First action |
|---|---|
| `pbkdf2_sha256$…` | hashcat -m 10000 (base64 digest) |
| `$2b$` | bcrypt -m 3200: tiny lists only |
