# JavaScript Analysis

> **Category:** Web · Recon · **Difficulty:** Beginner → Intermediate · **Lab demo:** `solves/s04_js.py` (verified ✔)
> **Related:** [03 Source inspection](../../challenge-types/source-code-inspection/README.md) · [05 API discovery](../../challenge-types/api-discovery/README.md) · [13 DOM XSS](../../challenge-types/dom-based-xss/README.md) · RE: JavaScript reversing
> **Practice first:** exercise W04 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview
- **What:** Reading, de-obfuscating and (if needed) running the site's client-side JavaScript to recover hidden endpoints, keys, client-side checks, and the logic the server expects.
- **Objective:** Find secrets shipped to the browser (API paths, debug keys, hardcoded passwords) or bypass checks done only in JS.
- **Concepts:** Minification vs obfuscation; string arrays; `atob`/`btoa`, `String.fromCharCode`, `eval`; source maps; client-side validation being advisory.
- **Why organisers use it:** Modern apps are mostly JS, so real bugs often start with "the bundle mentions `/api/internal/...`".
- **Difficulty:** Beginner (readable JS) to Intermediate/Advanced (heavy obfuscation, which overlaps with Reverse Engineering).

## Recognition
- **Descriptions:** "The login checks your password before sending it", "Our front-end is very secure", "Only the app can call the API", "Debug mode is disabled in production".
- **Title clues:** *client-side*, *obfuscated*, *minified*, *bundle*, *webpack*, *JS*, *front-end*.
- **Signals:** Login forms that respond instantly with no network request (client-side check); scripts named `app.min.js`, `main.<hash>.js`, `chunk-*.js`; variables like `_0x1a2b`; `eval(function(p,a,c,k,e,d)`; `//# sourceMappingURL=`.
- **Different from [03](../../challenge-types/source-code-inspection/README.md):** in 03 the secret is literally written; here it's computed or encoded by code.

## Prerequisites
- **Essential**
  - **Minified** = whitespace removed, short names: readable after pretty-printing. **Obfuscated** = deliberately transformed (string arrays, encoded literals, control-flow flattening).
  - Common decoders: `atob()` = base64-decode; `String.fromCharCode(72,105)` = "Hi"; `.split("").reverse().join("")` = reverse; `\x41`/`A` escapes; `parseInt(x,16)`.
  - **Anything in JS is public.** Keys, endpoints and "admin" flags in JS give no security.
- **Helpful**
  - **Source maps** (`.map` files) contain the original, un-minified source, sometimes with comments.
  - Webpack: modules are functions in an array/object; search by string to find the relevant module.
  - Running code safely: DevTools Console (same origin) or `node` (offline) for isolated pure functions.
- **Advanced**
  - De-obfuscators: `de4js`, `webcrack`, `synchrony` (for obfuscator.io output), `js-beautify`.
  - Breakpoints and `debugger;` statements; overriding functions in the Console; Local Overrides in DevTools.

## Tools
| Tool | Use here | How | Mistake |
|---|---|---|---|
| DevTools Sources | Pretty-print `{}`, search all files (Ctrl+Shift+F), breakpoints | F12 → Sources | Searching only the open file |
| DevTools Console | Call functions/decoders in page context | `atob("...")`, `_k()` | Running untrusted code that has side effects (sends requests) |
| node | Run extracted pure functions offline | `node -e 'console.log(...)'` | Running the *whole* bundle (it may call home) |
| js-beautify | Pretty-print | `pip install jsbeautifier; js-beautify app.js` | — |
| webcrack / synchrony | Undo obfuscator.io-style transforms | `npx webcrack app.js` | Expecting perfect output; still read manually |
| `source_mapper.py` | List JS files + endpoints + source maps | `python3 source_mapper.py http://t/` | — |
| `encoding_detector.py` | Decode the strings you extract | `python3 encoding_detector.py "<str>"` | — |

### Scripts and automation
- **`web/source_mapper.py`**: lists JS files, endpoints matched in JS (`/api/...`, `fetch(...)` targets), and `sourceMappingURL` references.
- **`shared/encoding_detector.py`**: decodes extracted string literals layer by layer (base64, hex, URL, reversed …).
- **Bulk-download JS for grep:**
  ```bash
  python3 source_mapper.py http://t/ --json | python3 -c "import json,sys;[print(u) for u in json.load(sys.stdin)['js']]" \
    | xargs -n1 curl -sO && grep -nE "api|admin|key|secret|token|flag|atob|fromCharCode" *.js
  ```

## Solving workflow
1. **List every script.** *Run:* `python3 source_mapper.py http://t/` or DevTools Network → JS. *Expect:* `/static/app.js`, chunks, third-party libs. *Ignore:* jQuery, React, analytics (vendor code).
2. **Check for source maps.** *Run:* `curl -sI http://t/static/app.js.map` and search for `sourceMappingURL`. *Interpret:* 200 means download it and read the original sources (`sources`/`sourcesContent` keys).
3. **Pretty-print and search** for: `fetch(`, `axios`, `XMLHttpRequest`, `/api`, `admin`, `debug`, `key`, `token`, `secret`, `password`, `flag`, `atob`, `fromCharCode`, `eval`.
4. **Decode literals statically** where possible (base64, char codes, reversed strings). *Why:* static decoding has no side effects.
5. **Trace usage.** Who calls `loadDebug()`? What header and value does it send? Rebuild the exact request.
6. **Reproduce the request yourself** with curl/requests, including any header the JS would add.
7. **If logic is too convoluted:** run the isolated function in node, or set a breakpoint and read the value at runtime.
8. **Client-side checks:** if the JS validates a password (`if (input === atob("..."))`), the answer is in the JS. If it hashes and compares, crack or invert it.

## Worked example (verified in the local lab)
**Challenge (fictional):** *"Debug tools are only available to developers. We turned `window.DEBUG` off in production."* Target: `http://localhost:5000/`.

**What the server ships:**
<!-- BEGIN lab-source routes/recon.py:app_js -->
_Vulnerable code: `challenges/web/scripts/lab/routes/recon.py`_

```python
@bp.get("/static/app.js")
def app_js():
    js = f"""// minified bundle (excerpt)
var _0x1a=["{base64.b64encode(b'/api/internal/debug').decode()[::-1]}","X-Debug-Key"];
function _k(){{return String.fromCharCode({",".join(map(str, _KEY_CODES))});}}
function loadDebug(){{fetch(atob(_0x1a[0].split("").reverse().join("")),{{headers:{{[_0x1a[1]]:_k()}}}});}}
// loadDebug() is only called when window.DEBUG === true
"""
    return Response(js, mimetype="application/javascript")
```
<!-- END lab-source routes/recon.py:app_js -->

**Solve script:**
<!-- BEGIN demo-code s04 -->
_File: `challenges/web/scripts/lab/solves/s04_js.py`_

```python
"""04 JavaScript analysis: recover an obfuscated endpoint and header key from a bundle."""
import base64
import re
import requests
from common import BASE, step, show, find_flag, done

step("Find script tags on the home page")
scripts = re.findall(r'<script[^>]+src="([^"]+)"', requests.get(BASE).text)
show("scripts", scripts)

js = requests.get(BASE + scripts[0]).text
show("bundle", js, 600)

step("String array entry is base64 written backwards: reverse, then base64-decode")
arr = re.search(r'var _0x1a=\["([^"]+)","([^"]+)"\]', js)
endpoint = base64.b64decode(arr.group(1)[::-1]).decode()
header = arr.group(2)
show("endpoint", endpoint)
show("header", header)

step("Key is built with String.fromCharCode(...): convert the numbers")
codes = re.search(r"fromCharCode\(([\d,]+)\)", js).group(1)
key = "".join(chr(int(c)) for c in codes.split(","))
show("key", key)

r = requests.get(BASE + endpoint, headers={header: key})
show("response", r.text)
done(find_flag(r.text))
```
<!-- END demo-code s04 -->

**Actual output:**
<!-- BEGIN demo-output s04 -->
```text
$ python3 solves/s04_js.py
[*] Find script tags on the home page
    scripts: ['/static/app.js']
    bundle: // minified bundle (excerpt)
var _0x1a=["==wZ1JWZk9Cbh5mclRnbp9SawF2L","X-Debug-Key"];
function _k(){return String.fromCharCode(100,98,103,45,50,48,50,54);}
function loadDebug(){fetch(atob(_0x1a[0].split("").reverse().join("")),{headers:{[_0x1a[1]]:_k()}});}
// loadDebug() is only called when window.DEBUG === true
[*] String array entry is base64 written backwards: reverse, then base64-decode
    endpoint: /api/internal/debug
    header: X-Debug-Key
[*] Key is built with String.fromCharCode(...): convert the numbers
    key: dbg-2026
    response: {"debug":true,"flag":"FLAG{client_side_secrets_are_public}"}
[+] FLAG: FLAG{client_side_secrets_are_public}
```
<!-- END demo-output s04 -->

**Interpretation:**
1. `_0x1a[0]` = `==wZ1JWZk9Cbh5mclRnbp9SawF2L`. It *ends* with `L` and *starts* with `==`, so base64 padding is at the front: the string is reversed. Reversing then base64-decoding gives `/api/internal/debug`.
2. `_k()` builds the key from char codes `100,98,103,45,50,48,50,54` = `dbg-2026`.
3. `loadDebug()` sends `X-Debug-Key: dbg-2026` to that endpoint. Sending the same request ourselves returns the flag. `window.DEBUG` only controlled whether the *browser* called it; the *server* never checked.

**Why it works:** The server trusted a secret that it had already given to every visitor inside the JS bundle.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s04 -->
_File: `challenges/web/scripts/lab/solves/s04_js.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 04 JavaScript analysis from a Kali terminal: fetch the bundle, decode the reversed base64 with rev | base64 -d,
# rebuild the String.fromCharCode key with printf, send the header with curl.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
T=http://localhost:5000
js=$(curl -s $T | grep -oP '<script[^>]+src="\K[^"]+' | head -1)
curl -s "$T$js" > /tmp/wk/w04.js
grep -oP 'var _0x1a=\[\K[^\]]+' /tmp/wk/w04.js
enc=$(grep -oP 'var _0x1a=\["\K[^"]+' /tmp/wk/w04.js); hdr=$(grep -oP 'var _0x1a=\["[^"]+","\K[^"]+' /tmp/wk/w04.js)
endpoint=$(echo "$enc" | rev | base64 -d); echo "[*] endpoint: $endpoint, header: $hdr"
key=$(for c in $(grep -oP 'fromCharCode\(\K[\d,]+' /tmp/wk/w04.js | tr , ' '); do printf "\\x$(printf %x $c)"; done); echo "[*] key: $key"
curl -s -H "$hdr: $key" "$T$endpoint" | tee /tmp/wk/w04; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w04 | head -1)"
```
<!-- END demo-kali s04 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s04 -->
```text
$ bash solves/s04_js.sh
"==wZ1JWZk9Cbh5mclRnbp9SawF2L","X-Debug-Key"
[*] endpoint: /api/internal/debug, header: X-Debug-Key
[*] key: dbg-2026
{"debug":true,"flag":"FLAG{client_side_secrets_are_public}"}

[+] FLAG: FLAG{client_side_secrets_are_public}
```
<!-- END demo-kali-output s04 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends
- **Reading vendor libraries:** skip minified React/jQuery; search for app-specific strings first.
- **Running the whole bundle in node:** it may need `window`, fail, or send requests. Extract the one function.
- **Forgetting headers:** the endpoint 401s because you didn't send the custom header the JS adds.
- **Assuming obfuscation means encryption:** it's almost always reversible locally, because the browser must be able to run it.
- **Dead end:** no app-specific JS, or JS only renders static content. Go back to server-side inputs.

### Advanced techniques and variations
- **Override functions live:** in Console, `window.DEBUG = true; loadDebug()` and watch Network.
- **Break on XHR/fetch** (DevTools Sources → XHR/fetch breakpoints) to land exactly where a request is built.
- **Local Overrides** (Sources → Overrides) to edit a served JS file permanently in your browser.
- **Webpack chunk discovery:** the runtime chunk contains a map of chunk IDs to filenames; fetch chunks the UI never loaded (admin features).
- **Electron/desktop apps:** `npx asar extract app.asar out/` gives the same JS.

## Quick reference
| | |
|---|---|
| **Recognise** | client-side check, `_0x` names, `atob`, "only the app can call", minified bundles |
| **First 3 actions** | list JS (source_mapper) · check `.map` · grep `api\|key\|secret\|flag\|atob\|fromCharCode` |
| **Tools** | DevTools Sources/Console, node, js-beautify/webcrack, encoding_detector.py |
| **Key commands** | `curl -s http://t/app.js \| js-beautify - \| grep -n fetch` |
| **Next steps** | endpoints → [05](../../challenge-types/api-discovery/README.md) · sinks with user input → [13](../../challenge-types/dom-based-xss/README.md) · logic check → reimplement & invert |
| **Pitfalls** | missing custom headers, running whole bundle, reading vendor code |
