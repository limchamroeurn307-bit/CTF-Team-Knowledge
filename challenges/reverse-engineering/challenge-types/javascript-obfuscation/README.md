# JavaScript obfuscation

> **Category:** Reverse Engineering · Language-specific · **Difficulty:** Beginner → Intermediate · **Owner:** P1 · **Lab demo:** `solves/s12_javascript_obfuscation.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [WebAssembly (WASM)](../webassembly/README.md) · [Java bytecode and Android apps](../java-and-android/README.md)
> **Practice first:** exercise R12 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Obfuscated JS hides its logic behind string arrays, hex escapes, rotations and `eval`. The code still has to produce real code at runtime, so hooking `eval`/`Function` or decoding statically reveals it.
- **Objective:** Recover the hidden stage, then reverse its check.
- **Concepts:** String-array obfuscation, eval/Function hooks, deobfuscators.
- **Typical difficulty:** Beginner → Intermediate.

## Recognition

- Names like `_0x3f9a`, long arrays of `'\x..'` strings, `eval(`, `Function(`, `atob`/`Buffer.from(..., 'base64')`.
- Web challenges: inline scripts on the page; Node: a single `.js` file.

## Prerequisites

- Replacing `globalThis.eval` turns direct calls into calls to your function.
- Run unknown JS only in a sandbox (a VM or a container), not in your browser profile.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| node | Run with hooks, evaluate pieces | `node -e "globalThis.eval = s => console.log(s); require('./x.js')"` |
| de4js / synchrony / webcrack | Automatic deobfuscators (not run here) | `npx synchrony x.js` |
| Browser devtools | Pretty-print, breakpoints in web challenges | Sources → {} pretty print |
| CyberChef | Decode base64/hex pieces | *From Base64* |

### Scripts and automation

- `challenges/shared/scripts/encoding_detector.py` for the encoded pieces

## Solving workflow

1. Pretty-print the file.
2. Find the sink that executes generated code (`eval`, `Function`, `setTimeout(string)`, `document.write`).
3. Hook the sink to print its argument (or decode statically).
4. Reverse the revealed check.

**If that fails:**
- Control-flow flattening → use a deobfuscator, then rename variables by hand.
- Anti-debug (`debugger` loops, timing checks) → patch them out before running.

## Worked example (verified in the local lab)

`checker.js`: a rotated array of hex-escaped base64 pieces, joined and passed to `eval`; then `check(argv[2])`.

Challenge files (`public/12/`): `checker.js`

<!-- BEGIN demo-code s12 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s12_javascript_obfuscation.py`_

```python
"""12 Obfuscated JavaScript: a rotated array of hex-escaped base64 pieces is joined and eval'd. Undo the rotation
and the base64 statically, read stage 2, invert its check."""
import base64
import re
from common import pub, sh, step, show, done, find_flag

js = pub("12", "checker.js").read_text()
arr = [bytes(s, "ascii").decode("unicode_escape") for s in re.findall(r"'((?:\\x[0-9a-f]{2})+)'", js.split("];")[0])]
n = int(re.search(r"\}\(_0x3f9a,(\d+)\)\)", js).group(1))
show("array pieces / rotation count", f"{len(arr)} / {n} (the loop runs n-1 times)")
for _ in range(n - 1):
    arr.append(arr.pop(0))
stage2 = base64.b64decode("".join(arr)).decode()
step("Stage 2 (what eval() would run):")
print("    " + stage2.replace("\n", "\n    ").rstrip())
key = [int(x) for x in re.search(r"const k = \[([^\]]*)\]", stage2).group(1).split(",")]
target = bytes.fromhex(re.search(r'const t = "([0-9a-f]+)"', stage2).group(1))
flag = "".join(chr(t ^ key[i % len(key)] ^ i) for i, t in enumerate(target))
show("check", sh(f"node {pub('12', 'checker.js')} '{flag}'").strip())
done(find_flag(flag))
```
<!-- END demo-code s12 -->

Output of the verified run:

<!-- BEGIN demo-output s12 -->
```text
$ python3 solves/s12_javascript_obfuscation.py
array pieces / rotation count: 15 / 5 (the loop runs n-1 times)
[*] Stage 2 (what eval() would run):
    function check(s) {
      const k = [152, 34, 188, 149, 79];
      const t = "de6fffd130f54bd4f619f75fd1f41ee35df2f232fc56c9e908f550c2d638f540";
      return s.split('').map((c, i) => (c.charCodeAt(0) ^ k[i % k.length] ^ i).toString(16).padStart(2, '0')).join('') === t;
    }
    check: Correct!
[+] FLAG: FLAG{hook_eval_to_unpack_the_js}
```
<!-- END demo-output s12 -->

**Why it works:** the eval hook prints stage 2 verbatim; its check XORs each character with a 5-byte key and the index, which is its own inverse.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s12 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s12_javascript_obfuscation.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 12 Obfuscated JavaScript from a Kali terminal: replace eval with console.log (a hook) so node prints the
# hidden stage instead of running it; then invert its check with a few lines of node.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=12; cd ../public/$N
node -e "globalThis.eval = s => console.log(s); try { require('./checker.js') } catch (e) {}" > /tmp/stage2.js
cat /tmp/stage2.js
node -e "
const src = require('fs').readFileSync('/tmp/stage2.js', 'utf8');
const k = JSON.parse(src.match(/const k = (\[[^\]]*\])/)[1]);
const t = Buffer.from(src.match(/const t = \"([0-9a-f]+)\"/)[1], 'hex');
console.log([...t].map((b, i) => String.fromCharCode(b ^ k[i % k.length] ^ i)).join(''));" | tee /tmp/r$N
node checker.js "$(cat /tmp/r$N)"
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
```
<!-- END demo-kali s12 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s12 -->
```text
$ bash solves/s12_javascript_obfuscation.sh
function check(s) {
  const k = [152, 34, 188, 149, 79];
  const t = "de6fffd130f54bd4f619f75fd1f41ee35df2f232fc56c9e908f550c2d638f540";
  return s.split('').map((c, i) => (c.charCodeAt(0) ^ k[i % k.length] ^ i).toString(16).padStart(2, '0')).join('') === t;
}

FLAG{hook_eval_to_unpack_the_js}
Correct!
[+] FLAG: FLAG{hook_eval_to_unpack_the_js}
```
<!-- END demo-kali-output s12 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Running the obfuscated script without the hook (it just runs).
- Forgetting the rotation step when decoding statically.

### Advanced techniques and variations

- Hook `Function.prototype.constructor` too (`(function(){}).constructor('…')`).
- AST-based deobfuscation with Babel for big samples.

## Quick reference

| Clue / situation | First action |
|---|---|
| `eval(` / `Function(` | Hook it to print the code |
| `_0x` names + string array | Undo rotation, decode the array |
