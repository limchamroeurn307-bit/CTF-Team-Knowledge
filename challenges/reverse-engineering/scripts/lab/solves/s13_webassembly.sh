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
