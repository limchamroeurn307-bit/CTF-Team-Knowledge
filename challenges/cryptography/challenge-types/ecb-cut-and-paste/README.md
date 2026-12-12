# AES-ECB block cut-and-paste

> **Category:** Cryptography · Symmetric · **Difficulty:** Intermediate · **Owner:** P2 · **Lab demo:** `solves/s17_ecb_cut_paste.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [ECB byte-at-a-time (chosen-plaintext)](../ecb-byte-at-a-time/README.md) · [CBC padding oracle](../cbc-padding-oracle/README.md)
> **Practice first:** exercise C17 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** ECB encrypts each 16-byte block independently, so ciphertext blocks can be cut from several tokens and glued into a new valid token.
- **Objective:** Make the server issue blocks you control, then rearrange them into a token with a privileged value (`role=admin`).
- **Concepts:** Block alignment, PKCS#7 padding, lack of integrity in encryption-only tokens.
- **Typical difficulty:** Intermediate: the block arithmetic is the whole challenge.

## Recognition

- A token/cookie whose length is a multiple of 16 and changes in 16-byte steps as your input grows.
- Identical input blocks give identical ciphertext blocks (send 32 × `A`).
- Plaintext format is known or guessable (`email=…&uid=10&role=user`).

## Prerequisites

- Counting bytes per block: position = prefix length + your input.
- PKCS#7: a block ending with *n* bytes of value *n*; a full block of padding is `0x10` × 16.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| ncat + bash coproc | Talk to a line-based oracle straight from the shell | `coproc NC { ncat host port; }` (see the Kali solution) |
| pwntools | Scripted talk to `nc` oracle services | `r = remote(host, port); r.sendline(...); r.recvline()` |
| Python | Block maths and `fold`-style splitting | `[t[i:i+16] for i in range(0, len(t), 16)]` |

### Scripts and automation

- `solves/common.py` `Remote(port)` (lab helper for line-based services)

## Solving workflow

1. Confirm ECB: repeated plaintext blocks → repeated ciphertext blocks.
2. Write down the plaintext layout and where your input lands.
3. Token 1: choose input so one block is exactly `admin` + valid PKCS#7 padding (11 × `0x0b`). Save that block.
4. Token 2: choose input length so `role=` ends exactly at a block boundary.
5. Forged token = token 2 up to that boundary + the saved block. Submit it.

**If that fails:**
- Server strips `&`/`=` from input: you can still move whole blocks; only the block contents you craft must avoid those characters.
- No padding control: put the privileged value in the middle and let a later block carry the real padding.

## Worked example (verified in the local lab)

Service on port 6017: `register <email>` returns an ECB-encrypted profile token, `login <hex>` decrypts it and checks `role=admin`.

Challenge files (`public/17/`): `README.txt`

<!-- BEGIN demo-code s17 -->
_File: `challenges/cryptography/scripts/lab/solves/s17_ecb_cut_paste.py`_

```python
"""17 ECB cut-and-paste: ECB encrypts 16-byte blocks independently, so blocks from different
tokens can be rearranged into a profile the server never issued."""
from common import Remote, step, show, done, find_flag

r = Remote(6017)
r.recvline()
step("Token 1: choose the email so that block 2 is exactly 'admin' + PKCS#7 padding")
#        block 1: 'email=' + 10 bytes        block 2: 'admin' + 11 x 0x0b
email1 = "A" * 10 + "admin" + "\x0b" * 11 + "Z"
t1 = bytes.fromhex(r.ask("register " + email1))
admin_block = t1[16:32]
step("Token 2: choose the email length so that 'role=' ends a block (6 + 13 + 13 = 32)")
t2 = bytes.fromhex(r.ask("register " + "bob@lab.test0"))
show("token 2 blocks", [t2[i:i + 16].hex() for i in range(0, len(t2), 16)])
forged = t2[:32] + admin_block
step("Forged token = first two blocks of token 2 + the 'admin' block of token 1")
res = r.ask("login " + forged.hex())
show("server", res)
done(find_flag(res))
```
<!-- END demo-code s17 -->

Output of the verified run:

<!-- BEGIN demo-output s17 -->
```text
$ python3 solves/s17_ecb_cut_paste.py
[*] Token 1: choose the email so that block 2 is exactly 'admin' + PKCS#7 padding
[*] Token 2: choose the email length so that 'role=' ends a block (6 + 13 + 13 = 32)
    token 2 blocks: ['15302912c51a4d7de3553fe793318f6c', 'deaebb53269776f2e6ef8db3212afa47', '29b1b56ad99668dd70c6c8a0c5c934f2']
[*] Forged token = first two blocks of token 2 + the 'admin' block of token 1
    server: welcome admin: FLAG{ecb_blocks_are_lego}
[+] FLAG: FLAG{ecb_blocks_are_lego}
```
<!-- END demo-output s17 -->

**Why it works:** the server decrypts each block on its own, so the `admin`+padding block from token 1 decrypts to the same bytes when appended to token 2's first two blocks.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s17 -->
_File: `challenges/cryptography/scripts/lab/solves/s17_ecb_cut_paste.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 17 ECB cut-and-paste from a Kali terminal: ncat as a coprocess, register two crafted emails,
# glue blocks together with bash substrings (32 hex chars = one 16-byte block) and log in.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
exec 2>&1        # tool notes on stderr appear in order with the rest
coproc NC { ncat 127.0.0.1 6017; }
exec {IN}<&"${NC[0]}" {OUT}>&"${NC[1]}"
ask() { printf '%s\n' "$1" >&$OUT; read -t 5 -r R <&$IN; echo "$R"; }
read -t 5 -r banner <&$IN; echo "    $banner"
# block 1 = 'email=' + 10 x A, block 2 = 'admin' + 11 bytes of 0x0b (a valid PKCS#7 tail)
T1=$(ask "register AAAAAAAAAAadmin$(printf '\x0b%.0s' {1..11})Z")
# 'email=' (6) + 13-char email + '&role=' ... puts the role value at the start of block 3
T2=$(ask "register bob@lab.test0")
echo "    token 2 blocks: $(fold -w32 <<< "$T2" | tr '\n' ' ')"
FORGED=${T2:0:64}${T1:32:32}
ask "login $FORGED" | tee /tmp/c17.txt
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/c17.txt | head -1)"
```
<!-- END demo-kali s17 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s17 -->
```text
$ bash solves/s17_ecb_cut_paste.sh
profile service: register <email> | login <hex>
    token 2 blocks: 15302912c51a4d7de3553fe793318f6c deaebb53269776f2e6ef8db3212afa47 29b1b56ad99668dd70c6c8a0c5c934f2 
welcome admin: FLAG{ecb_blocks_are_lego}
[+] FLAG: FLAG{ecb_blocks_are_lego}
```
<!-- END demo-kali-output s17 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Off-by-one in the prefix length (`email=` is 6 bytes).
- Forgetting that the last block must carry valid padding.
- Trying bit flips (that is CBC; ECB has no chaining).

### Advanced techniques and variations

- Same trick on cookies in web challenges (see [Web cryptography mistakes](../../../web/challenge-types/web-cryptography-mistakes/README.md)).
- Combine with [byte-at-a-time](../ecb-byte-at-a-time/README.md) to learn an unknown suffix first.

## Quick reference

| Clue / situation | First action |
|---|---|
| Token length grows in 16s, repeated blocks | ECB: cut and paste blocks |
| Need a value at block start | Pad your input so the boundary lands before it |
