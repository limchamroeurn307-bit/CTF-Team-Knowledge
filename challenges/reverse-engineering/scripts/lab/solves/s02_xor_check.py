"""02 XOR check: read `expected` and `key` from the binary's data and XOR them back."""
from common import pub, step, show, done
from pwn import ELF, context

context.log_level = "error"
elf = ELF(str(pub("02")), checksec=False)
step("Symbols `expected` and `key` are in .rodata (decompiler: in[i] ^ key[i % 4] == expected[i])")
n = elf.symbols["expected.size"] if "expected.size" in elf.symbols else None
exp_addr, key_addr = elf.symbols["expected"], elf.symbols["key"]
show("expected @", hex(exp_addr))
show("key @", hex(key_addr))
key = elf.read(key_addr, 4)
raw = elf.read(exp_addr, 64)
show("key bytes", key)
step("in[i] = expected[i] ^ key[i % 4]; stop at the closing brace")
dec = bytes(c ^ key[i % 4] for i, c in enumerate(raw))
flag = dec[:dec.index(b"}") + 1].decode()
show("decoded", flag)
done(flag)
