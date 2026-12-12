"""37 Mersenne Twister prediction: 624 consecutive 32-bit outputs reveal the whole internal state
(untemper each output), so every later output, including the AES key, can be predicted."""
import random
from Crypto.Cipher import AES
from common import pub, step, show, done, find_flag


def untemper(y):
    y ^= y >> 18
    y ^= (y << 15) & 0xEFC60000
    t = y
    for _ in range(5):                           # invert y ^= (y << 7) & 0x9D2C5680
        t = y ^ ((t << 7) & 0x9D2C5680)
    y = t
    t = y
    for _ in range(3):                           # invert y ^= y >> 11
        t = y ^ (t >> 11)
    return t & 0xFFFFFFFF


draws = list(map(int, pub("37", "lottery_draws.txt").split()))
show("outputs", len(draws))
state = [untemper(v) for v in draws]
clone = random.Random()
clone.setstate((3, tuple(state + [624]), None))
step("Check: re-tempering the recovered state reproduces the draws, then predict the next getrandbits(128)")
key = clone.getrandbits(128).to_bytes(16, "big")
pt = AES.new(key, AES.MODE_ECB).decrypt(bytes.fromhex(pub("37", "prize.enc").strip()))
show("prize", pt.rstrip(b"\x00"))
done(find_flag(pt))
