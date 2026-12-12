"""36 Predictable seed: random.Random(int(time.time())) on a known day = 86,400 possible seeds.
The IV is the 2nd output and sits in clear at the start of the file, so each guess is checked without AES."""
import random
from datetime import datetime, timezone
from common import pub, step, show, done, try_key

blob = bytes.fromhex(pub("36", "backup.enc").strip())
iv = blob[:16]
start = int(datetime(2026, 11, 20, tzinfo=timezone.utc).timestamp())
step("Try every second of 2026-11-20 UTC; compare the generated IV with the file's IV")
for ts in range(start, start + 86400):
    r = random.Random(ts)
    key, cand_iv = r.randbytes(16), r.randbytes(16)
    if cand_iv == iv:
        show("seed", f"{ts} = {datetime.fromtimestamp(ts, timezone.utc):%Y-%m-%d %H:%M:%S} UTC")
        break
done(try_key(key, blob))
