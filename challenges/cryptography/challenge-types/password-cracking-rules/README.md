# Password hashes: wordlists and rules

> **Category:** Cryptography · Hashes · **Difficulty:** Beginner → Intermediate · **Owner:** P2 · **Lab demo:** `solves/s23_wordlist_rules.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [PBKDF2 and slow hashes with weak parameters](../slow-hash-weak-parameters/README.md) · [Weak key derivation (PIN- and password-derived keys)](../weak-key-derivation/README.md)
> **Practice first:** exercise C23 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Fast hashes (MD5, SHA-1, SHA-256) of human passwords fall to wordlists plus rules that copy how people build passwords (capital letter, year, symbol).
- **Objective:** Turn the stated policy into a candidate generator (rules or masks) and crack the hash.
- **Concepts:** Hash modes, dictionary + mangling rules, masks, hybrid attacks.
- **Typical difficulty:** Beginner with hashcat; Intermediate when the policy must be inferred.

## Recognition

- A hex hash plus a wordlist or a password policy ('a word, a year, a symbol').
- Hash length: 32 hex = MD5/NTLM, 40 = SHA-1, 64 = SHA-256.
- The cracked password becomes a key or a login.

## Prerequisites

- Identify the hash type before cracking.
- hashcat attack modes: `-a 0` wordlist (+ `-r` rules), `-a 3` mask, `-a 6` wordlist + mask, `-a 7` mask + wordlist.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| hashcat | GPU/CPU cracking; mode 1400 = SHA-256, 0 = MD5, 100 = SHA-1 | `hashcat -m 1400 -a 6 hash.txt words.txt -j c '?d?d?d?d?s'` |
| John the Ripper | Auto-detects many formats; good rules | `john --wordlist=w.txt --rules hash.txt` |
| Python | Exact custom policies hashcat can't express | nested loops + `hashlib` |

**Common tool mistakes:** In a custom charset (`-1`), `?` starts a placeholder: write `??` for a literal `?` (this lab's first Kali attempt failed on exactly that). `--show` reads the potfile: a hash cracked earlier prints nothing new on the next run.

### Scripts and automation

- `challenges/shared/scripts/hash_identifier.py <hash>` (suggests the hash type and the hashcat mode)

## Solving workflow

1. Identify the hash and its hashcat mode.
2. Translate the policy: words → wordlist, 'capital first' → rule `c`, 'a year' → `?d?d?d?d`, 'a symbol' → custom charset.
3. Start with the smallest attack that fits; read the cracked value from the potfile.
4. Use the password as instructed (here: key = SHA-256('key:' + password)).

**If that fails:**
- Nothing cracks → widen one dimension at a time (more years, `best64.rule`, rockyou).
- Salted hashes: use the salted mode (`-m 1410` = sha256($pass.$salt) etc.).

## Worked example (verified in the local lab)

`hash.txt` is SHA-256 of a password; the README states the policy; `wordlist.txt` has 36 words.

Challenge files (`public/23/`): `README.txt`, `flag.enc`, `hash.txt`, `wordlist.txt`

<!-- BEGIN demo-code s23 -->
_File: `challenges/cryptography/scripts/lab/solves/s23_wordlist_rules.py`_

```python
"""23 Password cracking with rules: the policy says Word + year + symbol, so mangle the wordlist."""
import hashlib
from common import pub, step, show, done, try_key

target = pub("23", "hash.txt").strip()
words = pub("23", "wordlist.txt").split()
symbols = "!@#$%^&*?."
step(f"{len(words)} words x years 1950-2030 x {len(symbols)} symbols = {len(words) * 81 * len(symbols):,} candidates")
pw = next((cand for w in words for y in range(1950, 2031) for s in symbols
           if hashlib.sha256((cand := f"{w.capitalize()}{y}{s}").encode()).hexdigest() == target), None)
show("password", pw)
done(try_key(hashlib.sha256(("key:" + pw).encode()).digest(), bytes.fromhex(pub("23", "flag.enc").strip())))
```
<!-- END demo-code s23 -->

Output of the verified run:

<!-- BEGIN demo-output s23 -->
```text
$ python3 solves/s23_wordlist_rules.py
[*] 36 words x years 1950-2030 x 10 symbols = 29,160 candidates
    password: Mekong2026!
[+] FLAG: FLAG{wordlist_plus_rules}
```
<!-- END demo-output s23 -->

**Why it works:** 36 words × 10⁴ four-digit suffixes × 10 symbols is 3.6 million candidates, seconds for hashcat on a CPU.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s23 -->
_File: `challenges/cryptography/scripts/lab/solves/s23_wordlist_rules.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 23 Password policy -> hashcat hybrid attack: -a 6 = wordlist + mask. Rule -j c capitalises each word,
# mask ?d?d?d?d?1 appends a 4-digit year and one symbol from the custom charset -1
# (inside a charset, ?? is a literal ?). Mode 1400 = SHA-256.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
P=../public/23
rm -f /tmp/c23.pot
hashcat -m 1400 -a 6 $P/hash.txt $P/wordlist.txt -j c -1 '!@#$%^&*??.' '?d?d?d?d?1' \
  --potfile-path /tmp/c23.pot --quiet --force >/dev/null 2>&1 || true
pw=$(cut -d: -f2- /tmp/c23.pot)
echo "    hashcat: $(cat /tmp/c23.pot)"
F=$(cat $P/flag.enc); key=$(printf %s "key:$pw" | sha256sum | cut -d' ' -f1)
printf %s "${F:32}" | xxd -r -p | openssl enc -d -aes-256-cbc -K "$key" -iv "${F:0:32}" | tee /tmp/c23.txt; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/c23.txt | head -1)"
```
<!-- END demo-kali s23 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s23 -->
```text
$ bash solves/s23_wordlist_rules.sh
hashcat: 6490f331226005722a2cc9bf249dc91e05f1be1fec5b8e7bb2085d6196ba53ea:Mekong2026!
FLAG{wordlist_plus_rules}
[+] FLAG: FLAG{wordlist_plus_rules}
```
<!-- END demo-kali-output s23 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Wrong hash mode (hashcat reports *Token length exception*).
- Forgetting capitalisation rules.
- Cracking a slow hash with a huge list; check the speed first.

### Advanced techniques and variations

- PRINCE and combinator attacks for multi-word passphrases.
- Rule files: `best64.rule`, `OneRuleToRuleThemAll` for real-world leaks.

## Quick reference

| Clue / situation | First action |
|---|---|
| Fast hash + policy | hashcat hybrid `-a 6` + rule `-j c` |
| Unknown hash | `hash_identifier.py` / `hashcat --identify` |
