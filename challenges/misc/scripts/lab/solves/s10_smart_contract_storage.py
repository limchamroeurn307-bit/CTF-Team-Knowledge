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
