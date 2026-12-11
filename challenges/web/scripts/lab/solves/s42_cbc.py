"""42 Web crypto mistake: AES-CBC session cookie with no MAC. Flipping bits in the IV flips
the same bits in the first plaintext block, so 'role=guest' becomes 'role=admin'."""
import requests
from common import BASE, step, show, find_flag, done

s = requests.Session()
info = s.get(f"{BASE}/crypto/login", params={"user": "player"}).json()
show("login", info)
cookie = bytes.fromhex(s.cookies["enc_session"])
show("cookie length", f"{len(cookie)} bytes = 16 IV + {len(cookie) - 16} ciphertext (multiple of 16 -> block cipher)")
show("whoami", s.get(f"{BASE}/crypto/whoami").json())

step("Block 0 plaintext = 'role=guest;user=' (16 bytes). 'guest' sits at offsets 5..9")
step("P0 = Decrypt(C0) XOR IV  ->  new_IV = IV XOR old XOR new")
iv = bytearray(cookie[:16])
for i, (a, b) in enumerate(zip(b"guest", b"admin")):
    iv[5 + i] ^= a ^ b
forged = (bytes(iv) + cookie[16:]).hex()
r = requests.get(f"{BASE}/crypto/whoami", cookies={"enc_session": forged})
show("forged whoami", r.json())
done(find_flag(r.text))
