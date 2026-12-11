# Web Exploitation: Category Guide

**Owner:** Player 4 (Web). Everyone should be able to run the first 15 minutes of any web challenge.

This folder holds one chapter per web challenge type (42 total), plus [00-web-toolbox.md](00-web-toolbox.md), which covers installing and using every web tool once. Each chapter follows the same A–J layout: overview, recognition, knowledge, tools, method, worked demo, scripts, mistakes, advanced techniques, quick reference.

**Every worked demonstration was executed** against the local lab in [`LAB/web-lab/`](../../LAB/web-lab/). The code and output in each chapter are copied in by `meta/sync_demos.py` from the verified run ([RESULTS.md](../../LAB/web-lab/RESULTS.md)), so the text cannot drift from what actually ran. To reproduce everything:

```bash
cd LAB/web-lab
pip install -r requirements.txt          # flask, requests, lxml, pyjwt, pycryptodome, graphene, websockets, playwright
python3 run_all.py                        # starts 7 local services, runs 42 solves, prints PASS/FAIL
python3 run_all.py 08 27                  # just two demos
```

> ⚠️ **Authorisation.** Everything here is for CTF targets and your own labs. The lab binds to 127.0.0.1 only. Never point these techniques or the toolkit at systems you don't have written permission to test.

---

## 1. The first 15 minutes on any web challenge

| Minute | Do | Chapter |
|---|---|---|
| 0–2 | Read the description twice. Write down: target URL(s), whether source code is given, flag format, any hint words. | [Universal workflow](../Shared-Fundamentals/01-universal-ctf-solving-workflow.md) |
| 2–5 | Open the site with Burp (or browser devtools, Network tab) recording. Click every link and button once. | [06](06-http-request-and-response-analysis.md) |
| 5–7 | `robots.txt`, `sitemap.xml`, `/.git/HEAD`, `/.env`, view-source, JS files. | [01](01-website-structure-discovery.md), [03](03-source-code-inspection.md), [04](04-javascript-analysis.md), [41](41-container-and-deployment-misconfiguration.md) |
| 7–9 | Look at every cookie and token: decode them. | [07](07-cookie-and-session-analysis.md), [27](27-jwt-vulnerabilities.md) |
| 9–12 | List every input (query params, form fields, JSON keys, headers, file uploads). Send `'`, `"`, `{{7*7}}`, `<b>x`, `../` to each and compare responses. | [response_analyzer.py](../../SCRIPTS/ctf-toolkit/web/response_analyzer.py) |
| 12–15 | Start `ffuf`/`directory_enum_helper.py` in the background. Pick the top hypothesis and go deep. | [02](02-directory-and-file-discovery.md) |

If source code is provided, **read it first**: it changes everything. See [40 Source code review](40-source-code-review.md).

## 2. Symptom → chapter map

Use this when you see something and need to know what it means.

| You observe | Likely type | Chapter |
|---|---|---|
| `'` gives a 500 or a database error | SQL injection | [08](08-sql-injection.md) |
| `'` changes the page but no error; `' AND 1=1-- -` vs `' AND 1=2-- -` differ | Blind SQLi | [09](09-blind-sql-injection.md) |
| Input appears in the HTML response unescaped | Reflected XSS | [12](12-reflected-xss.md) / [10](10-cross-site-scripting.md) |
| Input stored and shown to others, plus a "report to admin" button | Stored XSS | [11](11-stored-xss.md) |
| JS reads `location.hash`/`location.search` into `innerHTML`/`eval` | DOM XSS | [13](13-dom-based-xss.md) |
| `{{7*7}}` renders as `49` | SSTI | [21](21-server-side-template-injection.md) |
| Parameter named `url=`, `link=`, `webhook=`, `fetch=`, "preview" feature | SSRF | [15](15-server-side-request-forgery.md) |
| `?page=about`, `?file=`, `?lang=en` (PHP) | LFI / RFI | [16](16-local-file-inclusion.md), [17](17-remote-file-inclusion.md) |
| `?download=report.pdf`, `/static?f=` | Path traversal | [18](18-path-traversal.md) |
| Upload form (avatar, document) | File upload | [19](19-file-upload-vulnerabilities.md) |
| "Ping", "lookup", "convert", "diagnostic" features | Command injection | [20](20-command-injection.md) |
| Endpoint accepts XML, `.docx`/`.svg` upload, SOAP | XXE | [22](22-xml-external-entity-injection.md) |
| Cookie starts `gASV` / `rO0AB` / `O:4:"` / `Tz` | Insecure deserialization | [23](23-insecure-deserialization.md) |
| Cookie starts `eyJ` and has two dots | JWT | [27](27-jwt-vulnerabilities.md) |
| Cookie is base64 JSON with no signature | Cookie tampering | [07](07-cookie-and-session-analysis.md) |
| URLs/API calls contain numeric or guessable IDs | IDOR | [26](26-idor.md) |
| Admin page exists but link hidden | Broken access control | [25](25-broken-access-control.md) |
| JSON login endpoint | Auth bypass (types, NoSQL `{"$ne":null}`) | [24](24-authentication-bypass.md) |
| Coupon / balance / one-time action | Race condition, business logic | [30](30-race-conditions.md), [39](39-business-logic-vulnerabilities.md) |
| Node.js + "merge", "extend", "settings", `__proto__` in source | Prototype pollution | [31](31-prototype-pollution.md) |
| `/graphql`, `{"query":` | GraphQL | [35](35-graphql-vulnerabilities.md) |
| `ws://`, `wss://` in JS | WebSocket | [36](36-websocket-vulnerabilities.md) |
| "Login with ..." | OAuth | [37](37-oauth-weaknesses.md) |
| `X-Cache`, `Age`, `CF-Cache-Status` headers | Cache poisoning | [33](33-cache-poisoning.md) |
| Front-end proxy + "admin blocked" | Request smuggling | [32](32-http-request-smuggling.md) |
| `Access-Control-Allow-Origin` reflects your Origin | CORS | [34](34-cors-misconfiguration.md) |
| Hex/base64 cookie that's a multiple of 16 bytes | Web crypto (ECB/CBC) | [42](42-web-cryptography-mistakes.md) |

## 3. Chapters

**Reconnaissance:** [01 Structure](01-website-structure-discovery.md) · [02 Directories](02-directory-and-file-discovery.md) · [03 Source](03-source-code-inspection.md) · [04 JavaScript](04-javascript-analysis.md) · [05 APIs](05-api-discovery.md) · [06 HTTP](06-http-request-and-response-analysis.md) · [07 Cookies](07-cookie-and-session-analysis.md)

**Common vulnerabilities:** [08 SQLi](08-sql-injection.md) · [09 Blind SQLi](09-blind-sql-injection.md) · [10 XSS](10-cross-site-scripting.md) · [11 Stored XSS](11-stored-xss.md) · [12 Reflected XSS](12-reflected-xss.md) · [13 DOM XSS](13-dom-based-xss.md) · [14 CSRF](14-cross-site-request-forgery.md) · [15 SSRF](15-server-side-request-forgery.md) · [16 LFI](16-local-file-inclusion.md) · [17 RFI](17-remote-file-inclusion.md) · [18 Path traversal](18-path-traversal.md) · [19 Upload](19-file-upload-vulnerabilities.md) · [20 Command injection](20-command-injection.md) · [21 SSTI](21-server-side-template-injection.md) · [22 XXE](22-xml-external-entity-injection.md) · [23 Deserialization](23-insecure-deserialization.md) · [24 Auth bypass](24-authentication-bypass.md) · [25 Access control](25-broken-access-control.md) · [26 IDOR](26-idor.md) · [27 JWT](27-jwt-vulnerabilities.md) · [28 Session fixation](28-session-fixation.md) · [29 Password reset](29-password-reset-weaknesses.md) · [30 Race conditions](30-race-conditions.md)

**Advanced:** [31 Prototype pollution](31-prototype-pollution.md) · [32 Request smuggling](32-http-request-smuggling.md) · [33 Cache poisoning](33-cache-poisoning.md) · [34 CORS](34-cors-misconfiguration.md) · [35 GraphQL](35-graphql-vulnerabilities.md) · [36 WebSocket](36-websocket-vulnerabilities.md) · [37 OAuth](37-oauth-weaknesses.md) · [38 API authorization](38-api-authorization-flaws.md) · [39 Business logic](39-business-logic-vulnerabilities.md) · [40 Source review](40-source-code-review.md) · [41 Deployment misconfig](41-container-and-deployment-misconfiguration.md) · [42 Web crypto](42-web-cryptography-mistakes.md)

## 4. Learning order for a new web player

1. **Week 1:** 06 → 01 → 02 → 03 → 07 → 08 (HTTP literacy, then the most common bug)
2. **Week 2:** 12 → 11 → 13 → 10 → 14 (the client-side family, in order of difficulty)
3. **Week 3:** 18 → 16 → 20 → 21 → 15 → 19 (server-side file and code execution)
4. **Week 4:** 26 → 25 → 24 → 27 → 38 → 39 (auth and logic: the most common in modern CTFs)
5. **Then:** 09, 22, 23, 28–37, 40–42

Practice targets (free): PortSwigger Web Security Academy (best single resource), picoCTF web, OverTheWire Natas, TryHackMe web rooms, and this lab.
