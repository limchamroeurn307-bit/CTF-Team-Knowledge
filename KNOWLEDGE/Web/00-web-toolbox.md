# 00. Web Toolbox: Install Once, Use Everywhere

Every web chapter's section D lists the tools for that type with type-specific commands. This file is the full reference: what each tool is, install, core usage, and the mistakes that cost time. Chapters link here instead of repeating it.

Platform assumption: Kali Linux or Ubuntu VM. Commands use `apt`; macOS users replace with `brew`.

---

## Burp Suite Community Edition
- **What:** An intercepting proxy. Your browser sends traffic through Burp; you see, edit, replay and fuzz every request.
- **When:** Always, from minute one. It's the single most important web tool.
- **Install:** Preinstalled on Kali (`burpsuite`). Otherwise download from portswigger.net (free Community edition). Use Burp's built-in Chromium (**Proxy → Open browser**) so you don't have to install certificates.
- **Core workflow:**
  1. **Proxy → HTTP history:** every request the browser made. Filter by host (**Target → Scope**, then tick "Show only in-scope items").
  2. Right-click a request → **Send to Repeater** (Ctrl+R). Edit, press Send, compare responses. This is where 80% of manual testing happens.
  3. **Intruder:** mark a position with `§…§` and load a payload list. The Community edition is rate-limited, so use ffuf or `response_analyzer.py` for big lists.
  4. **Decoder:** base64, URL, hex and HTML, chained.
  5. **Comparer:** diff two responses word by word (useful for blind bugs).
- **Shortcuts:** Ctrl+R (to Repeater), Ctrl+Space (send in Repeater), Ctrl+U (URL-encode selection), Ctrl+Shift+U (decode).
- **Common mistakes:**
  - Intercept left **on**, so the browser hangs. Turn it off unless you are editing a request in flight.
  - Not noticing Burp's "Update Content-Length" being off after editing a body by hand.
  - Testing in Repeater with a stale session cookie. Refresh it from HTTP history.

## OWASP ZAP
- **What:** A free, open-source alternative to Burp, with an unrestricted automated scanner and fuzzer.
- **When:** When you want the free fuzzer without Burp's throttling, or a quick passive scan.
- **Install:** `sudo apt install zaproxy`, or the zaproxy.org installer.
- **Usage:** Manual Explore → launch browser; **Fuzz** (right-click request → Attack → Fuzz). The automated scanner is noisy and rarely finds CTF bugs, so use it only for passive hints.
- **Mistake:** Running "Active Scan" on CTF infrastructure that forbids automated scanning. Read the rules.

## Browser developer tools (F12)
- **Elements:** the live DOM after JavaScript ran (view-source shows the original HTML; the two can differ).
- **Console:** run JS in the page's origin: `document.cookie`, `fetch('/api/x').then(r=>r.text()).then(console.log)`.
- **Network:** every request with headers, timing and initiator. Right-click → *Copy as cURL* gives you a replayable command.
- **Sources:** JS files; press `{}` to pretty-print, then set breakpoints. Check for `webpack://` source maps.
- **Application:** cookies (with HttpOnly/SameSite flags), localStorage and sessionStorage, service workers.
- **Mistake:** Editing a cookie in devtools while an HttpOnly flag hides it from `document.cookie`. Devtools still shows it and that's fine. But XSS payloads can't read HttpOnly cookies, so plan exfiltration of page data instead.

## curl
- **What:** Command-line HTTP client. Exact control, scriptable, easy to share.
- **Install:** preinstalled.
- **Essentials:**
  ```bash
  curl -i URL                         # include response headers
  curl -v URL                         # full request+response headers (debug)
  curl -X DEBUG URL                   # any method
  curl -H 'X-Forwarded-For: 10.0.0.5' URL
  curl -b 'session=abc' -c jar.txt URL    # send cookie / save cookies
  curl -d 'a=1&b=2' URL               # POST form (sets Content-Type automatically)
  curl --json '{"a":1}' URL           # POST JSON (curl >= 7.82)
  curl -F 'file=@shell.phtml;type=image/png' URL   # multipart upload with chosen MIME
  curl --path-as-is 'URL/../../etc/passwd'         # stop curl normalising ../
  curl -G --data-urlencode 'q=<script>' URL         # URL-encode a GET param
  curl -k https://...                 # ignore TLS errors (CTF self-signed certs)
  curl -x http://127.0.0.1:8080 URL   # send through Burp
  ```
- **Mistakes:** Forgetting `--path-as-is` (curl silently resolves `../`). Shell quoting: use single quotes around payloads containing `$`, `!` and backticks.

## Python `requests`
- **What:** The scripting tool for anything repetitive: blind extraction, multi-step exploits, races.
- **Install:** `pip install requests`
- **Essentials:**
  ```python
  import requests
  s = requests.Session()                          # keeps cookies between requests
  r = s.post(URL, data={"u": "a"})                # form
  r = s.post(URL, json={"u": None})               # JSON (can send null/true/[]/{})
  r = s.get(URL, params={"q": "a'b"})             # auto URL-encodes
  r = s.get(URL, headers={"X-Forwarded-For": "10.0.0.1"}, allow_redirects=False)
  r.status_code, r.headers, r.text, r.json(), s.cookies.get_dict()
  proxies = {"http": "http://127.0.0.1:8080"}     # route through Burp to debug
  ```
- **Mistakes:** `requests` normalises some things (it won't send malformed headers or raw `../` in all cases). Use raw sockets for smuggling ([32](32-http-request-smuggling.md)). Forgetting `allow_redirects=False` hides the 302 that carried the interesting `Location` header.

## ffuf
- **What:** A fast web fuzzer: content discovery, parameter discovery, virtual hosts, any FUZZ position.
- **Install:** `sudo apt install ffuf` or `go install github.com/ffuf/ffuf/v2@latest`
- **Essentials:**
  ```bash
  ffuf -u http://t/FUZZ -w /usr/share/seclists/Discovery/Web-Content/common.txt
  ffuf -u http://t/FUZZ -w words.txt -e .php,.bak,.txt -mc all -fc 404
  ffuf -u http://t/FUZZ -w words.txt -fs 1234            # filter responses of size 1234 (soft-404)
  ffuf -u 'http://t/api?FUZZ=1' -w params.txt -fs 42      # parameter discovery
  ffuf -u http://t/ -H 'Host: FUZZ.t.ctf' -w subs.txt -fs 0   # virtual hosts
  ffuf -u http://t/login -X POST -d 'user=admin&pass=FUZZ' -w pw.txt -fr 'invalid'
  ffuf -recursion -recursion-depth 2 ...
  ```
- **Wordlists:** `sudo apt install seclists` → `/usr/share/seclists/Discovery/Web-Content/` (`common.txt`, `raft-medium-directories.txt`, `api/api-endpoints.txt`).
- **Mistakes:** Not filtering soft-404s, so thousands of "200" results appear. Run once, note the common size, then add `-fs`. Too many threads (`-t`) on a small CTF box can get you rate-limited or banned.

## gobuster / feroxbuster
- **gobuster:** `gobuster dir -u http://t -w common.txt -x php,txt -b 404`; also `dns` and `vhost` modes.
- **feroxbuster:** recursive by default; good for deep trees: `feroxbuster -u http://t -w common.txt`.
- **Mistake:** gobuster aborts when the server returns 200 for random paths. Use `--exclude-length`.

## sqlmap
- **What:** Automated SQL injection detection and exploitation.
- **Install:** `sudo apt install sqlmap`
- **Essentials:**
  ```bash
  sqlmap -u 'http://t/item?id=1' --batch --dbs
  sqlmap -r request.txt --batch -p q --level 3 --risk 2       # request saved from Burp
  sqlmap -u URL --batch -D db -T users --dump
  sqlmap -u URL --technique=B --string='Welcome'              # boolean blind with a TRUE marker
  ```
- **Mistakes:** Running it before understanding the bug (you learn nothing and may miss a WAF trick). Many CTFs forbid it or rate-limit it. sqlmap can't see second-order or JSON-nested injections unless told (`--second-url`, `*` marker in the request file).

## nuclei
- **What:** Template-based scanner for known CVEs and misconfigurations.
- **Install:** `go install -v github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest`
- **Use:** `nuclei -u http://t -tags exposure,misconfig`. Useful when a challenge runs real third-party software (a CMS, Jenkins, Grafana): it finds the CVE quickly.
- **Mistake:** Expecting it to find custom-app bugs. It won't.

## Other tools referenced by chapters
| Tool | For | Install |
|---|---|---|
| `jwt_tool` | JWT attacks (alg confusion, kid injection, cracking) | `pip install jwt_tool` or git clone ticarpi/jwt_tool |
| `hashcat` | crack JWT HMAC (`-m 16500`), hashes | `apt install hashcat` |
| `tplmap` / `SSTImap` | SSTI detection & exploitation | git clone vladko312/SSTImap |
| `commix` | command injection automation | `apt install commix` |
| `XSStrike` / `dalfox` | XSS discovery | `pip`/`go install` |
| `ysoserial` / `phpggc` | Java / PHP deserialization gadget chains | GitHub releases |
| `graphql-voyager`, `InQL`, `clairvoyance` | GraphQL mapping (clairvoyance works even with introspection off) | GitHub / Burp extension |
| `smuggler.py`, Burp **HTTP Request Smuggler** ext. | request smuggling detection | GitHub / BApp store |
| `git-dumper` | dump exposed `.git` (or our `git_dumper.py`) | `pip install git-dumper` |
| `webhook.site`, `interactsh`, `ngrok` | receive exfiltrated data / callbacks from targets | web / `go install` |
| CyberChef | encode/decode anything | gchq.github.io/CyberChef (works offline as a saved HTML file) |

## Team toolkit (this repo)
| Script | One-line purpose |
|---|---|
| [`web/http_inspector.py`](../../SCRIPTS/ctf-toolkit/web/http_inspector.py) | First look at a URL: headers, cookies (auto-decoded), comments, forms, flags |
| [`web/directory_enum_helper.py`](../../SCRIPTS/ctf-toolkit/web/directory_enum_helper.py) | Content discovery with soft-404 calibration, 403 recursion, backup variants |
| [`web/response_analyzer.py`](../../SCRIPTS/ctf-toolkit/web/response_analyzer.py) | Send payload lists to one FUZZ point and flag differences (status/len/time/errors/reflection) |
| [`web/blind_extractor.py`](../../SCRIPTS/ctf-toolkit/web/blind_extractor.py) | Boolean/time blind extraction with binary search; sqlite/mysql/postgres/mssql |
| [`web/jwt_inspector.py`](../../SCRIPTS/ctf-toolkit/web/jwt_inspector.py) | Decode, crack HS* secrets, forge (incl. alg=none) |
| [`web/source_mapper.py`](../../SCRIPTS/ctf-toolkit/web/source_mapper.py) | Same-origin crawl: pages, forms, params, JS endpoints, source maps, secrets |
| [`web/git_dumper.py`](../../SCRIPTS/ctf-toolkit/web/git_dumper.py) | Rebuild a repo from an exposed `/.git/` (loose objects + packs) |
| [`shared/encoding_detector.py`](../../SCRIPTS/ctf-toolkit/shared/encoding_detector.py) | Peel nested encodings (base64/hex/gzip/url/...) |

All tested: see [TEST_RESULTS.md](../../SCRIPTS/ctf-toolkit/tests/TEST_RESULTS.md).
