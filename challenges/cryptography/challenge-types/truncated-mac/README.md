# MACs with short or truncated tags

> **Category:** Cryptography · Hashes · **Difficulty:** Beginner · **Owner:** P2 · **Lab demo:** `solves/s24_truncated_mac.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Hash length extension](../hash-length-extension/README.md) · [Hash collisions and the birthday bound](../hash-collisions-birthday/README.md)
> **Practice first:** exercise C24 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** A MAC is only as strong as its tag length. A tag truncated to 8 or 16 bits can simply be guessed when the verifier allows many tries.
- **Objective:** Forge a valid tag for a forbidden message by trying every possible short tag.
- **Concepts:** Tag length vs. forgery probability (2^−t per try), online guessing.
- **Typical difficulty:** Beginner.

## Recognition

- Tags of 2–4 hex characters.
- A `verify` endpoint with no rate limit.
- Signing refuses the message you need (`admin`).

## Prerequisites

- HMAC(k, m) truncated to t bits: 2^t possible tags.
- Each guess succeeds with probability 2^−t; expected 2^(t−1) tries.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| ncat + bash coproc | Talk to a line-based oracle straight from the shell | `coproc NC { ncat host port; }` (see the Kali solution) |
| pwntools | Scripted talk to `nc` oracle services | `r = remote(host, port); r.sendline(...); r.recvline()` |

### Scripts and automation

- `solves/common.py` `Remote(port)` (lab helper)

## Solving workflow

1. Get a sample tag to learn the length/format.
2. Loop over all 2^t tags for the target message and send `verify`.
3. Stop at the first `valid` reply.

**If that fails:**
- t = 32 with rate limits: look for a different bug (length extension, timing on the comparison).
- Tag compared byte by byte with early exit: [timing side channel](../timing-side-channel/README.md).

## Worked example (verified in the local lab)

Service on port 6024: `sign <msg>` (refuses `role=admin`) and `verify <msg> <tag>` with a 1-byte tag.

Challenge files (`public/24/`): `README.txt`

<!-- BEGIN demo-code s24 -->
_File: `challenges/cryptography/scripts/lab/solves/s24_truncated_mac.py`_

```python
"""24 Truncated MAC: a 1-byte tag has only 256 values, so guess the tag for the forbidden message."""
from common import Remote, step, show, done, find_flag

r = Remote(6024)
r.recvline()
show("sign role=user", r.ask("sign role=user"))
show("sign role=admin", r.ask("sign role=admin"))
step("Try all 256 two-hex-digit tags for 'role=admin'")
for t in range(256):
    res = r.ask(f"verify role=admin {t:02x}")
    if res.startswith("valid"):
        show(f"tag {t:02x}", res)
        break
done(find_flag(res))
```
<!-- END demo-code s24 -->

Output of the verified run:

<!-- BEGIN demo-output s24 -->
```text
$ python3 solves/s24_truncated_mac.py
sign role=user: bb
    sign role=admin: refused
[*] Try all 256 two-hex-digit tags for 'role=admin'
    tag 16: valid. FLAG{truncated_mac_is_guessable}
[+] FLAG: FLAG{truncated_mac_is_guessable}
```
<!-- END demo-output s24 -->

**Why it works:** with 256 possible tags, at most 256 requests are needed; the server cannot tell guessing from honest use.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s24 -->
_File: `challenges/cryptography/scripts/lab/solves/s24_truncated_mac.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 24 Truncated MAC from a Kali terminal: the tag is 1 byte, so try all 256 hex values for 'role=admin'.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
coproc NC { ncat 127.0.0.1 6024; }
exec {IN}<&"${NC[0]}" {OUT}>&"${NC[1]}"
ask() { printf '%s\n' "$1" >&$OUT; read -t 5 -r R <&$IN; echo "$R"; }
read -t 5 -r _ <&$IN
echo "    sign role=user  -> $(ask 'sign role=user')"
echo "    sign role=admin -> $(ask 'sign role=admin')"
for t in $(seq 0 255); do
  res=$(ask "verify role=admin $(printf %02x $t)")
  [[ $res == valid* ]] && { echo "    tag $(printf %02x $t): $res"; break; }
done
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' <<< "$res" | head -1)"
```
<!-- END demo-kali s24 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s24 -->
```text
$ bash solves/s24_truncated_mac.sh
sign role=user  -> bb
    sign role=admin -> refused
    tag 16: valid. FLAG{truncated_mac_is_guessable}
[+] FLAG: FLAG{truncated_mac_is_guessable}
```
<!-- END demo-kali-output s24 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Sending tags without zero padding (`a` instead of `0a`).
- Trying to reverse HMAC instead of guessing.

### Advanced techniques and variations

- Truncated GCM tags (32 bits) leak the authentication key after several forgeries.
- CBC-MAC with variable-length messages: splice forgeries.

## Quick reference

| Clue / situation | First action |
|---|---|
| Tag ≤ 16 bits, unlimited verify | Try every tag |
