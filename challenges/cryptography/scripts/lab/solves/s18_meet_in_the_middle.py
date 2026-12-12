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
