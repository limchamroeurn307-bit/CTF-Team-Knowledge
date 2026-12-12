"""16 Weak key derivation: key = SHA-256(4-digit PIN) -> only 10,000 keys. Try them all."""
import hashlib
from common import pub, step, show, done, try_key

ct = bytes.fromhex(pub("16", "flag.enc").strip())
show("file", f"{len(ct)} bytes = 16 IV + {len(ct) - 16} ciphertext")
step("For each PIN 0000-9999: key = SHA-256(pin); a wrong key almost always fails the PKCS#7 padding check")
for pin in range(10000):
    flag = try_key(hashlib.sha256(f"{pin:04d}".encode()).digest(), ct)
    if flag:
        show("PIN", f"{pin:04d}")
        break
done(flag)
