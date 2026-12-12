"""13 WebAssembly: parse the module's sections, take the expected bytes from the data segment and the XOR
constant from the code (i32.const k; i32.xor). check() tests ((in[i] ^ k) + i) & 255 == mem[1024 + i]."""
from common import pub, sh, step, show, done, find_flag

w = pub("13", "checker.wasm").read_bytes()
assert w[:4] == b"\0asm"


def uleb(b, i):
    r = s = 0
    while True:
        x = b[i]; i += 1; r |= (x & 0x7F) << s; s += 7
        if not x & 0x80:
            return r, i


secs, i = {}, 8
while i < len(w):
    sid = w[i]; size, i = uleb(w, i + 1); secs[sid] = w[i:i + size]; i += size
names = {1: "type", 3: "function", 5: "memory", 7: "export", 10: "code", 11: "data"}
show("sections", ", ".join(f"{names.get(k, k)}({len(v)}B)" for k, v in secs.items()))
data = secs[11]
off, j = uleb(data, 3)                                   # count, flags=0, i32.const <off>
ln, j = uleb(data, j + 1)                                # skip `end`, then length
expected = data[j:j + ln]
show("data segment", f"{ln} bytes at memory offset {off}")
code = secs[10]
def sleb(b, i):
    r = s = 0
    while True:
        x = b[i]; i += 1; r |= (x & 0x7F) << s; s += 7
        if not x & 0x80:
            return (r - (1 << s) if x & 0x40 else r), i


k = None
for p in range(len(code) - 3):
    if code[p] == 0x41:                                  # i32.const <signed LEB128>
        v, q = sleb(code, p + 1)
        if code[q] == 0x73:                              # followed by i32.xor
            k = v; break
show("xor constant (i32.const k before i32.xor 0x73)", hex(k))
step("Invert: in[i] = ((expected[i] - i) & 255) ^ k")
flag = "".join(chr(((e - n) & 0xFF) ^ k) for n, e in enumerate(expected))
show("check", sh(f"node {pub('13', 'run.js')} '{flag}'").strip())
done(find_flag(flag))
