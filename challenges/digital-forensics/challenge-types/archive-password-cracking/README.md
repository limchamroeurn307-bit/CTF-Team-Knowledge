# Password-protected archives

> **Category:** Digital Forensics · Files · **Difficulty:** Beginner · **Owner:** P1 · **Lab demo:** `solves/s07_zip_password.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Embedded and appended files (carving)](../embedded-files/README.md) · [File signatures and repairing headers](../file-signatures/README.md)
> **Practice first:** exercise F07 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** ZIP/RAR/7z/PDF protected by a weak password: crack it with a wordlist (or exploit ZipCrypto's weakness).
- **Objective:** Recover the password and extract the content.
- **Concepts:** Dictionary attacks, hash extraction (`zip2john`), ZipCrypto vs AES, known-plaintext attack.
- **Typical difficulty:** Beginner (wordlist) to Intermediate (bkcrack).

## Recognition

- `unzip` asks for a password; `7z l -slt` shows `Encrypted = +` and the method.
- A wordlist or a hint in the challenge (`rockyou`, a theme).

## Prerequisites

- ZipCrypto (legacy) is weak: with 12 known plaintext bytes bkcrack recovers the keys without the password.
- AES-encrypted ZIPs need password cracking.
- Generate candidate lists from the theme (names, places, dates).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| john + zip2john / rar2john | Extract hash, crack with a wordlist | `zip2john backup.zip > h; john --wordlist=rockyou.txt h` |
| hashcat | GPU cracking (modes 17200–17230 ZIP, 13600 WinZip AES) | `hashcat -m 17200 h wordlist` |
| fcrackzip | Simple ZIP brute force | `fcrackzip -u -D -p rockyou.txt backup.zip` |
| bkcrack | ZipCrypto known-plaintext attack | `bkcrack -C a.zip -c file -p known.bin` |

### Scripts and automation

- shared `hash_identifier.py` (identify/crack extracted hashes)
- `challenges/shared/scripts/file_triage.py <file>` (real type by magic bytes, extension mismatch, next steps)

## Solving workflow

1. Inspect: encryption method and member names (`7z l -slt`, `unzip -lv`).
2. Try the obvious first: empty password, challenge name, hints.
3. Dictionary attack (john/hashcat or a Python loop for small lists).
4. ZipCrypto + known file inside (e.g. a standard PNG header): bkcrack.
5. Extract and continue.

## Worked example (verified in the local lab)

`backup.zip` (ZipCrypto) and a 20-word `wordlist.txt`.

Challenge files (`public/07/`): `backup.zip`, `wordlist.txt`

<!-- BEGIN demo-code s07 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s07_zip_password.py`_

```python
"""07 Archive password cracking: try a wordlist against the encrypted ZIP (zip2john + john works the same way)."""
import zipfile
from common import pub, step, show, done, find_flag

z = zipfile.ZipFile(pub("07", "backup.zip"))
info = z.infolist()[0]
show("member", f"{info.filename} (encrypted: {bool(info.flag_bits & 1)}, method {info.compress_type})")
words = pub("07", "wordlist.txt").read_text().split()
step(f"Dictionary attack with {len(words)} words (ZipCrypto: a wrong password usually fails the CRC check)")
for i, w in enumerate(words, 1):
    try:
        data = z.read(info, pwd=w.encode())
    except Exception:
        continue
    if find_flag(data):
        show("password", f"{w} (attempt {i})")
        show("content", data.decode().strip())
        break
done(find_flag(data))
```
<!-- END demo-code s07 -->

Output of the verified run:

<!-- BEGIN demo-output s07 -->
```text
$ python3 solves/s07_zip_password.py
member: flag.txt (encrypted: True, method 0)
[*] Dictionary attack with 20 words (ZipCrypto: a wrong password usually fails the CRC check)
    password: angkorwat (attempt 16)
    content: FLAG{weak_zip_passwords_fall_fast}
[+] FLAG: FLAG{weak_zip_passwords_fall_fast}
```
<!-- END demo-output s07 -->

**Why it works:** a wrong password fails ZipCrypto's check (or the CRC), so the loop stops at the right word.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s07 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s07_zip_password.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 07 Encrypted ZIP from a Kali terminal: inspect with 7z/unzip, dictionary attack with fcrackzip, extract.
# (Same with john:  zip2john backup.zip > h.txt; john --wordlist=wordlist.txt h.txt; john --show h.txt)
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
W=$(mktemp -d); cp ../public/07/backup.zip ../public/07/wordlist.txt $W/; cd $W
unzip -Z -v backup.zip | grep -E 'file name|encrypted|compression method' | head -3 || true
pw=$(fcrackzip -u -D -p wordlist.txt backup.zip | grep -oP 'pw == \K\S+')
echo "[*] fcrackzip: password = $pw"
unzip -o -P "$pw" backup.zip >/dev/null && cat flag.txt | tee /tmp/f07
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f07 | head -1)"
```
<!-- END demo-kali s07 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s07 -->
```text
$ bash solves/s07_zip_password.sh
compression method:                             none (stored)
  file security status:                           encrypted
[*] fcrackzip: password = angkorwat
FLAG{weak_zip_passwords_fall_fast}
[+] FLAG: FLAG{weak_zip_passwords_fall_fast}
```
<!-- END demo-kali-output s07 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Cracking a ZIP whose password is in the challenge text.
- Huge wordlists before themed small ones.
- Forgetting rules (capitalisation, appended digits): `john --rules`.

### Advanced techniques and variations

- bkcrack on ZipCrypto with partial known plaintext.
- PDF/Office password hashes: `pdf2john`, `office2john`.

## Quick reference

| Clue / situation | First action |
|---|---|
| Encrypted ZIP + wordlist | zip2john + john |
| ZipCrypto + known file content | bkcrack |
