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
