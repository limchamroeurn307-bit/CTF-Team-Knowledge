# WebAssembly (WASM)

> **Category:** Reverse Engineering · Language-specific · **Difficulty:** Intermediate · **Owner:** P1 · **Lab demo:** `solves/s13_webassembly.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [JavaScript obfuscation](../javascript-obfuscation/README.md) · [Custom VMs and bytecode](../custom-vm-bytecode/README.md)
> **Practice first:** exercise R13 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** WASM is a compact stack-machine bytecode run by browsers and Node. A module has typed sections: functions, memory, exports, code and data segments.
- **Objective:** Disassemble the check function, read the constants and data segment, invert the logic.
- **Concepts:** Sections, LEB128 integers, linear memory, stack operations (`i32.const`, `i32.xor`, `i32.load8_u`).
- **Typical difficulty:** Intermediate.

## Recognition

- File starts with `\0asm` (`00 61 73 6d 01 00 00 00`).
- Web page loading a `.wasm` via `WebAssembly.instantiate`.

## Prerequisites

- LEB128: 7 bits per byte, high bit = more bytes; `i32.const` uses the signed form (0x42 is `c2 00`).
- Section ids: 1 type, 3 function, 5 memory, 7 export, 10 code, 11 data.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| wabt: wasm2wat / wasm-decompile | Text format or pseudo-C (apt install wabt; not available in this lab) | `wasm2wat checker.wasm` |
| node | Instantiate, inspect exports and memory | `new WebAssembly.Instance(new WebAssembly.Module(buf))` |
| Ghidra + WASM plugin | Decompile bigger modules | ghidra-wasm-plugin |
| Browser devtools | Step through WASM in Sources | breakpoints on wasm functions |

### Scripts and automation

- A 30-line Python section parser is in the worked example (no dependencies)

## Solving workflow

1. List exports and imports (what JS calls, what WASM calls back).
2. Disassemble the check function (wasm2wat) and the data segments.
3. Rewrite the loop in Python and invert it.
4. Verify with the provided JS loader.

**If that fails:**
- Large modules compiled from C/Rust → wasm-decompile or Ghidra, then treat it like C.
- Dynamic: set memory/inputs from node and call exports directly.

## Worked example (verified in the local lab)

`checker.wasm` exports `check(len)` and `memory`; `run.js` copies the input to memory[0] and calls it.

Challenge files (`public/13/`): `checker.wasm`, `run.js`

<!-- BEGIN demo-code s13 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s13_webassembly.py`_

```python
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
```
<!-- END demo-code s13 -->

Output of the verified run:

<!-- BEGIN demo-output s13 -->
```text
$ python3 solves/s13_webassembly.py
sections: type(6B), function(2B), memory(3B), export(18B), code(70B), data(36B)
    data segment: 29 bytes at memory offset 1024
    xor constant (i32.const k before i32.xor 0x73): 0x42
[*] Invert: in[i] = ((expected[i] - i) & 255) ^ k
    check: Correct!
[+] FLAG: FLAG{wasm_is_a_stack_machine}
```
<!-- END demo-output s13 -->

**Why it works:** check compares `((in[i] ^ 0x42) + i) & 255` with the data segment at offset 1024, so the inverse is `((t - i) & 255) ^ 0x42`.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s13 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s13_webassembly.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 13 WebAssembly from a Kali terminal. With wabt installed, `wasm2wat checker.wasm` shows the code
# (apt install wabt; not available in this lab). Here: xxd + node read the module's memory and exports directly.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=13; cd ../public/$N
xxd checker.wasm | head -4
node -e "
const m = new WebAssembly.Module(require('fs').readFileSync('checker.wasm'));
console.log('exports:', WebAssembly.Module.exports(m).map(e => e.name + ':' + e.kind).join(' '));
const i = new WebAssembly.Instance(m);
const mem = new Uint8Array(i.exports.memory.buffer);
let n = 0; while (mem[1024 + n]) n++;                         // data segment at 1024 (i32.const 1024 in the data section)
const exp = mem.slice(1024, 1024 + n);
const k = (exp[0] ^ 'F'.charCodeAt(0));                        // known plaintext 'F' at i = 0 gives the XOR key
console.log('expected bytes:', n, 'xor key from known plaintext:', '0x' + k.toString(16));
console.log([...exp].map((b, j) => String.fromCharCode(((b - j) & 255) ^ k)).join(''));" | tee /tmp/r$N
node run.js "$(grep -ao 'FLAG{[^}]*}' /tmp/r$N)"
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
```
<!-- END demo-kali s13 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s13 -->
```text
$ bash solves/s13_webassembly.sh
00000000: 0061 736d 0100 0000 0106 0160 017f 017f  .asm.......`....
00000010: 0302 0100 0503 0100 0107 1202 0563 6865  .............che
00000020: 636b 0000 066d 656d 6f72 7902 000a 4601  ck...memory...F.
00000030: 4401 017f 2000 411d 4704 4041 000f 0b02  D... .A.G.@A....
exports: check:function memory:memory
expected bytes: 29 xor key from known plaintext: 0x42
FLAG{wasm_is_a_stack_machine}
Correct!
[+] FLAG: FLAG{wasm_is_a_stack_machine}
```
<!-- END demo-kali-output s13 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Reading a signed LEB constant as unsigned (0x42 is encoded as two bytes).
- Forgetting the data segment's memory offset.

### Advanced techniques and variations

- Emscripten modules: most logic is in big functions with a C runtime; search for the check via imports like `puts`.
- Patch the module (wasm2wat → edit → wat2wasm).

## Quick reference

| Clue / situation | First action |
|---|---|
| `\0asm` magic | wasm2wat / parse sections |
| Only JS loader visible | Inspect `instance.exports` in node |
