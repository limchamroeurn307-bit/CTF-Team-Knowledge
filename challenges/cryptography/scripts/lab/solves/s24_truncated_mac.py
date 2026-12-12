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
