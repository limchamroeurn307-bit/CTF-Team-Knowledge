# Blockchain: smart contract storage and bytecode

> **Category:** Misc · Blockchain · **Difficulty:** Beginner → Intermediate · **Owner:** all · **Lab demo:** `solves/s10_smart_contract_storage.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Multi-stage puzzles](../multi-stage-puzzles/README.md)
> **Practice first:** exercise M10 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Everything on a public chain is readable: `private` in Solidity only stops other contracts from reading a variable. Storage slots, transaction inputs and bytecode can all be inspected.
- **Objective:** Read a 'secret' from contract storage (or calldata/bytecode) and use it.
- **Concepts:** Storage layout (one 32-byte slot per variable, packing), strings and mappings via keccak256, eth_getStorageAt.
- **Typical difficulty:** Beginner → Intermediate (exploiting contract logic is Advanced).

## Recognition

- A Solidity source, an address and an RPC URL (or a dump of storage).
- Variables marked `private` holding passwords.

## Prerequisites

- Slot i for the i-th state variable (packed when they fit in 32 bytes).
- Strings ≤ 31 bytes: data and length*2 in one slot; longer: slot = length*2+1, data at keccak256(slot), +1, …
- Mapping value: keccak256(key . slot).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Foundry `cast` | Read storage and compute hashes against a node (not installed here) | `cast storage ADDR 2 --rpc-url URL` · `cast keccak 0x…` |
| web3.py / ethers | Scripted RPC calls | `w3.eth.get_storage_at(addr, 2)` |
| jq | Read JSON dumps | `jq '.storage'` |
| Dedaub / panoramix / heimdall | Decompile bytecode (not run here) | online / CLI |

### Scripts and automation

- `Crypto.Hash.keccak` (pycryptodome) computes Ethereum's keccak256 (not the same as SHA3-256)

## Solving workflow

1. Map state variables to slots from the source (or from bytecode SLOADs).
2. Read the slots (`cast storage` / RPC / given dump).
3. Decode: addresses (last 20 bytes), bools, short/long strings, mapping entries.
4. Use the value (call `unlock`, or it is the flag).

**If that fails:**
- Secret passed in a transaction → read the transaction's input data.
- Logic bugs (reentrancy, tx.origin, overflow in old Solidity) → write an attacker contract (Foundry tests).

## Worked example (verified in the local lab)

`Vault.sol` stores a password in a `private string`; `storage_dump.json` holds eth_getStorageAt results for the deployed contract.

Challenge files (`public/10/`): `Vault.sol`, `storage_dump.json`

<!-- BEGIN demo-code s10 -->
_File: `challenges/misc/scripts/lab/solves/s10_smart_contract_storage.py`_

```python
"""10 Smart contract storage: `private` variables are still stored on-chain. Solidity puts a long string's
length*2+1 in its slot and the bytes at keccak256(slot), keccak256(slot)+1, ..."""
import json
from Crypto.Hash import keccak
from common import pub, step, show, done, find_flag

src = pub("10", "Vault.sol").read_text()
show("state variables", [l.strip() for l in src.splitlines() if "// slot" in l])
st = {int(k, 16): bytes.fromhex(v[2:]) for k, v in json.loads(pub("10", "storage_dump.json").read_text())["storage"].items()}
show("slot 0 (owner)", "0x" + st[0][12:].hex())
show("slot 1 (locked)", int.from_bytes(st[1], "big"))
v = int.from_bytes(st[2], "big")
step(f"slot 2 = {v}: odd -> long string of {(v - 1) // 2} bytes stored from keccak256(uint256(2))")
base = int.from_bytes(keccak.new(digest_bits=256, data=(2).to_bytes(32, "big")).digest(), "big")
n = (v - 1) // 2
data = b"".join(st[base + i] for i in range((n + 31) // 32))[:n]
show("keccak256(slot 2)", hex(base))
show("password", data)
done(find_flag(data))
```
<!-- END demo-code s10 -->

Output of the verified run:

<!-- BEGIN demo-output s10 -->
```text
$ python3 solves/s10_smart_contract_storage.py
state variables: ['address public owner;        // slot 0', 'bool public locked = true;   // slot 1', "string private password;     // slot 2: 'private' only means other contracts can't read it"]
    slot 0 (owner): 0x5b38da6a701c568545dcfcb03fcb875f56beddc4
    slot 1 (locked): 1
[*] slot 2 = 79: odd -> long string of 39 bytes stored from keccak256(uint256(2))
    keccak256(slot 2): 0x405787fa12a823e0f2b7631cc41b3ba8828b3321ca811111fa75cd3aa3bb5ace
    password: b'FLAG{private_storage_is_public_onchain}'
[+] FLAG: FLAG{private_storage_is_public_onchain}
```
<!-- END demo-output s10 -->

**Why it works:** slot 2 holds 71 = 35*2+1, so the string is 35 bytes long and its data starts at keccak256(uint256(2)).

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s10 -->
_File: `challenges/misc/scripts/lab/solves/s10_smart_contract_storage.sh` (run from `solves/`)_

```bash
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
```
<!-- END demo-kali s10 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s10 -->
```text
$ bash solves/s10_smart_contract_storage.sh
address public owner;        // slot 0
    bool public locked = true;   // slot 1
    string private password;     // slot 2: 'private' only means other contracts can't read it
0x0 0x0000000000000000000000005b38da6a701c568545dcfcb03fcb875f56beddc4
0x1 0x0000000000000000000000000000000000000000000000000000000000000001
0x2 0x000000000000000000000000000000000000000000000000000000000000004f
0x405787fa12a823e0f2b7631cc41b3ba8828b3321ca811111fa75cd3aa3bb5ace 0x464c41477b70726976617
0x405787fa12a823e0f2b7631cc41b3ba8828b3321ca811111fa75cd3aa3bb5acf 0x6e636861696e7d0000000
0x3 0x0000000000000000000000000000000000000000000000000000000000000000
0x4 0x0000000000000000000000000000000000000000000000000000000000000000
[*] slot 2 = 79 -> long string, 39 bytes
[*] data starts at keccak256(slot 2) = 0x405787fa12a823e0f2b7631cc41b3ba8828b3321ca811111fa75cd3aa3bb5ace
FLAG{private_storage_is_public_onchain}
[+] FLAG: FLAG{private_storage_is_public_onchain}
```
<!-- END demo-kali-output s10 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Using SHA3-256 instead of keccak256 (different padding).
- Reading a long string's slot as text.

### Advanced techniques and variations

- Proxy contracts: data lives in the proxy, at EIP-1967 slots.
- Packed variables: several small types share one slot, right-aligned.

## Quick reference

| Clue / situation | First action |
|---|---|
| `private` secret | Read its storage slot |
| Long string | data at keccak256(slot) |
