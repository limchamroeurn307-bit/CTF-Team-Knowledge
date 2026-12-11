# Glossary

| Term | Meaning |
|---|---|
| **Admin bot** | A headless browser run by the organisers that visits URLs you submit while logged in as admin; the target of client-side attacks (XSS, CSRF, CORS). |
| **AEAD** | Authenticated encryption with associated data (AES-GCM, ChaCha20-Poly1305): encryption *and* integrity in one primitive. |
| **ASLR** | Address Space Layout Randomization: randomises memory addresses each run (PWN). |
| **Base64 / base64url** | Binary-to-text encodings; base64url uses `-` and `_` and usually drops `=` padding (JWT). |
| **Blind (injection)** | The response never shows the data; you infer it from true/false differences or timing. |
| **Cache key** | The request parts a cache uses to decide whether two requests are "the same". |
| **CBC** | Cipher Block Chaining: each plaintext block is XORed with the previous ciphertext block; malleable without a MAC. |
| **Context (XSS)** | Where your input lands in the page (HTML body, attribute, JS string, URL); decides which characters break out. |
| **CORS** | Cross-Origin Resource Sharing: response headers allowing other origins to read responses. |
| **CSRF** | Cross-Site Request Forgery: making a victim's browser send an authenticated request. |
| **CSWSH** | Cross-Site WebSocket Hijacking: CSRF for the WebSocket handshake. |
| **DTD / entity** | XML Document Type Definition; entities are named substitutions (external ones load files/URLs → XXE). |
| **ECB** | Electronic Codebook mode: identical plaintext blocks give identical ciphertext blocks. |
| **Exfiltration** | Sending stolen data to a server you control. |
| **Flag** | The secret string proving a solve, e.g. `FLAG{...}`. Verified only when the scoreboard accepts it. |
| **Gadget (chain)** | Existing code fragments chained to achieve an effect (ROP gadgets in PWN; deserialization/prototype-pollution gadgets in web). |
| **HMAC** | Keyed hash used to sign data; secure only with a strong secret. |
| **HttpOnly** | Cookie flag hiding the cookie from JavaScript (`document.cookie`). |
| **IDOR / BOLA** | Insecure Direct Object Reference / Broken Object Level Authorization: accessing objects by ID without an ownership check. |
| **Introspection** | GraphQL's built-in schema query (`__schema`). |
| **JWT** | JSON Web Token: `header.payload.signature`, base64url-encoded. |
| **Magic bytes** | Fixed bytes at the start of a file identifying its format (`89 50 4E 47` = PNG). |
| **Mass assignment** | Binding all request fields onto an object, letting users set fields like `role`. |
| **Oracle** | Any observable behaviour that answers a yes/no question for the attacker. |
| **Origin / Site** | Origin = scheme + host + port. Site = scheme + registrable domain (ports and subdomains ignored). |
| **PKCE** | OAuth extension binding an authorization code to the client that requested it. |
| **Prototype pollution** | Adding properties to `Object.prototype` in JavaScript so all objects inherit them. |
| **Race condition / TOCTOU** | Time-of-check to time-of-use gap exploited by concurrent requests. |
| **RCE** | Remote Code Execution. |
| **SameSite** | Cookie attribute (Strict/Lax/None) limiting when cookies are sent on cross-site requests. |
| **Sink / source** | Source = where attacker data enters; sink = a dangerous operation it reaches (`innerHTML`, `eval`, SQL, shell). |
| **Soft-404** | A server returning 200 with an error page for missing paths. |
| **SSRF** | Server-Side Request Forgery: making the server fetch URLs you choose. |
| **SSTI** | Server-Side Template Injection: user input evaluated as template code. |
| **Unkeyed input** | A request part that affects the response but isn't in the cache key. |
| **Webshell** | A small server-side script giving command execution via HTTP. |
| **XXE** | XML External Entity injection. |
