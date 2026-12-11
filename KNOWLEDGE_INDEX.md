# Knowledge Index

Layout: `challenges/<category>/challenge-types/<type>/README.md` (type guide) and `.../<type>/<challenge-name-event-year>/writeup.md` (real challenge). Category tool notes: `challenges/<category>/tools/README.md`; category scripts: `challenges/<category>/scripts/`. Shared workflow, competition and training guidance: [challenges/shared/README.md](challenges/shared/README.md).

## Categories
| Category | Owner | Type guides | Tools | Scripts | Status |
|---|---|---|---|---|---|
| web | P4 | 42 | [tools](challenges/web/tools/README.md) | [scripts](challenges/web/scripts/README.md) (7 tested) + [lab](challenges/web/scripts/lab/) | ✅ complete: 42/42 worked examples verified; [exercises](challenges/web/scripts/lab/EXERCISES.md) |
| cryptography | P2 | 0 | — | [lab](challenges/cryptography/scripts/lab/) (WIP) | 🔄 lab in progress: 15/44 worked examples pass |
| pwn | P3 | 0 | — | — | ⏳ planned |
| reverse-engineering | P1 | 0 | — | — | ⏳ planned |
| digital-forensics | P1 | 0 | — | — | ⏳ planned |
| osint | all | 0 | — | — | ⏳ planned |
| misc | all | 0 | — | — | ⏳ planned |
| shared | all | — | [fundamentals](challenges/shared/README.md) | [scripts](challenges/shared/scripts/README.md) (5 tested) | ✅ |

Folders are created only when a type guide or the first challenge is added (no empty folders).

## Web type guides
Every guide has: Overview · Recognition · Prerequisites · Tools (incl. scripts) · Solving workflow · Worked example (code and output copied from the verified lab run) · Troubleshooting and advanced approaches · Quick reference. Triage tables (first 15 minutes, symptom → type) are in [web tools](challenges/web/tools/README.md).

| # | Type guide | Group | Difficulty | Verified lab solve |
|---|---|---|---|---|
| 01 | [Website Structure Discovery](challenges/web/challenge-types/website-structure-discovery/README.md) | Recon | Beginner | [`s01_structure.py`](challenges/web/scripts/lab/solves/s01_structure.py) |
| 02 | [Directory and File Discovery](challenges/web/challenge-types/directory-and-file-discovery/README.md) | Recon | Beginner | [`s02_dirs.py`](challenges/web/scripts/lab/solves/s02_dirs.py) |
| 03 | [Source-Code Inspection (Client-Side HTML)](challenges/web/challenge-types/source-code-inspection/README.md) | Recon | Beginner | [`s03_source.py`](challenges/web/scripts/lab/solves/s03_source.py) |
| 04 | [JavaScript Analysis](challenges/web/challenge-types/javascript-analysis/README.md) | Recon | Beginner → Intermediate | [`s04_js.py`](challenges/web/scripts/lab/solves/s04_js.py) |
| 05 | [API Discovery](challenges/web/challenge-types/api-discovery/README.md) | Recon | Beginner → Intermediate | [`s05_api.py`](challenges/web/scripts/lab/solves/s05_api.py) |
| 06 | [HTTP Request and Response Analysis](challenges/web/challenge-types/http-request-and-response-analysis/README.md) | Recon | Beginner | [`s06_http.py`](challenges/web/scripts/lab/solves/s06_http.py) |
| 07 | [Cookie and Session Analysis](challenges/web/challenge-types/cookie-and-session-analysis/README.md) | Recon / Auth | Beginner → Intermediate | [`s07_cookie.py`](challenges/web/scripts/lab/solves/s07_cookie.py) |
| 08 | [SQL Injection (In-Band / UNION / Error-Based)](challenges/web/challenge-types/sql-injection/README.md) | Injection | Beginner → Intermediate | [`s08_sqli.py`](challenges/web/scripts/lab/solves/s08_sqli.py) |
| 09 | [Blind SQL Injection (Boolean and Time-Based)](challenges/web/challenge-types/blind-sql-injection/README.md) | Injection | Intermediate | [`s09_blind.py`](challenges/web/scripts/lab/solves/s09_blind.py) |
| 10 | [Cross-Site Scripting (XSS): Core Method and Injection Contexts](challenges/web/challenge-types/cross-site-scripting/README.md) | Client-side | Beginner → Intermediate | [`s10_xss_context.py`](challenges/web/scripts/lab/solves/s10_xss_context.py) |
| 11 | [Stored XSS](challenges/web/challenge-types/stored-xss/README.md) | Client-side | Beginner → Intermediate | [`s11_stored_xss.py`](challenges/web/scripts/lab/solves/s11_stored_xss.py) |
| 12 | [Reflected XSS](challenges/web/challenge-types/reflected-xss/README.md) | Client-side | Beginner → Intermediate | [`s12_reflected_xss.py`](challenges/web/scripts/lab/solves/s12_reflected_xss.py) |
| 13 | [DOM-Based XSS](challenges/web/challenge-types/dom-based-xss/README.md) | Client-side | Intermediate | [`s13_dom_xss.py`](challenges/web/scripts/lab/solves/s13_dom_xss.py) |
| 14 | [Cross-Site Request Forgery (CSRF)](challenges/web/challenge-types/cross-site-request-forgery/README.md) | Client-side | Intermediate | [`s14_csrf.py`](challenges/web/scripts/lab/solves/s14_csrf.py) |
| 15 | [Server-Side Request Forgery (SSRF)](challenges/web/challenge-types/server-side-request-forgery/README.md) | Server-side | Intermediate | [`s15_ssrf.py`](challenges/web/scripts/lab/solves/s15_ssrf.py) |
| 16 | [Local File Inclusion (LFI)](challenges/web/challenge-types/local-file-inclusion/README.md) | Server-side | Beginner → Intermediate | [`s16_lfi.py`](challenges/web/scripts/lab/solves/s16_lfi.py) |
| 17 | [Remote File Inclusion (RFI)](challenges/web/challenge-types/remote-file-inclusion/README.md) | Server-side | Beginner → Intermediate | [`s17_rfi.py`](challenges/web/scripts/lab/solves/s17_rfi.py) |
| 18 | [Path Traversal (Directory Traversal)](challenges/web/challenge-types/path-traversal/README.md) | Server-side | Beginner → Intermediate | [`s18_traversal.py`](challenges/web/scripts/lab/solves/s18_traversal.py) |
| 19 | [File Upload Vulnerabilities](challenges/web/challenge-types/file-upload-vulnerabilities/README.md) | Server-side | Beginner → Intermediate | [`s19_upload.py`](challenges/web/scripts/lab/solves/s19_upload.py) |
| 20 | [OS Command Injection](challenges/web/challenge-types/command-injection/README.md) | Server-side | Beginner → Intermediate | [`s20_cmdi.py`](challenges/web/scripts/lab/solves/s20_cmdi.py) |
| 21 | [Server-Side Template Injection (SSTI)](challenges/web/challenge-types/server-side-template-injection/README.md) | Server-side | Intermediate | [`s21_ssti.py`](challenges/web/scripts/lab/solves/s21_ssti.py) |
| 22 | [XML External Entity Injection (XXE)](challenges/web/challenge-types/xml-external-entity-injection/README.md) | Server-side | Intermediate | [`s22_xxe.py`](challenges/web/scripts/lab/solves/s22_xxe.py) |
| 23 | [Insecure Deserialization](challenges/web/challenge-types/insecure-deserialization/README.md) | Server-side | Intermediate → Advanced | [`s23_pickle.py`](challenges/web/scripts/lab/solves/s23_pickle.py) |
| 24 | [Authentication Bypass](challenges/web/challenge-types/authentication-bypass/README.md) | Auth | Beginner → Intermediate | [`s24_authbypass.py`](challenges/web/scripts/lab/solves/s24_authbypass.py) |
| 25 | [Broken Access Control (Vertical Privilege Escalation)](challenges/web/challenge-types/broken-access-control/README.md) | Auth | Beginner | [`s25_bac.py`](challenges/web/scripts/lab/solves/s25_bac.py) |
| 26 | [IDOR (Insecure Direct Object Reference)](challenges/web/challenge-types/idor/README.md) | Auth | Beginner | [`s26_idor.py`](challenges/web/scripts/lab/solves/s26_idor.py) |
| 27 | [JWT Vulnerabilities](challenges/web/challenge-types/jwt-vulnerabilities/README.md) | Auth / Crypto | Intermediate | [`s27_jwt.py`](challenges/web/scripts/lab/solves/s27_jwt.py) |
| 28 | [Session Fixation](challenges/web/challenge-types/session-fixation/README.md) | Auth | Intermediate | [`s28_fixation.py`](challenges/web/scripts/lab/solves/s28_fixation.py) |
| 29 | [Password Reset Weaknesses](challenges/web/challenge-types/password-reset-weaknesses/README.md) | Auth | Intermediate | [`s29_reset.py`](challenges/web/scripts/lab/solves/s29_reset.py) |
| 30 | [Race Conditions (Web)](challenges/web/challenge-types/race-conditions/README.md) | Logic | Intermediate | [`s30_race.py`](challenges/web/scripts/lab/solves/s30_race.py) |
| 31 | [Prototype Pollution (JavaScript)](challenges/web/challenge-types/prototype-pollution/README.md) | Advanced | Intermediate → Advanced | [`s31_proto.py`](challenges/web/scripts/lab/solves/s31_proto.py) |
| 32 | [HTTP Request Smuggling](challenges/web/challenge-types/http-request-smuggling/README.md) | Advanced | Advanced | [`s32_smuggling.py`](challenges/web/scripts/lab/solves/s32_smuggling.py) |
| 33 | [Web Cache Poisoning](challenges/web/challenge-types/cache-poisoning/README.md) | Advanced | Advanced | [`s33_cache.py`](challenges/web/scripts/lab/solves/s33_cache.py) |
| 34 | [CORS Misconfiguration](challenges/web/challenge-types/cors-misconfiguration/README.md) | Advanced | Intermediate | [`s34_cors.py`](challenges/web/scripts/lab/solves/s34_cors.py) |
| 35 | [GraphQL Vulnerabilities](challenges/web/challenge-types/graphql-vulnerabilities/README.md) | Advanced | Intermediate | [`s35_graphql.py`](challenges/web/scripts/lab/solves/s35_graphql.py) |
| 36 | [WebSocket Vulnerabilities](challenges/web/challenge-types/websocket-vulnerabilities/README.md) | Advanced | Intermediate | [`s36_websocket.py`](challenges/web/scripts/lab/solves/s36_websocket.py) |
| 37 | [OAuth Weaknesses](challenges/web/challenge-types/oauth-weaknesses/README.md) | Advanced | Advanced | [`s37_oauth.py`](challenges/web/scripts/lab/solves/s37_oauth.py) |
| 38 | [API Authorization Flaws (Mass Assignment / BOPLA / BFLA)](challenges/web/challenge-types/api-authorization-flaws/README.md) | Advanced | Intermediate | [`s38_massassign.py`](challenges/web/scripts/lab/solves/s38_massassign.py) |
| 39 | [Business Logic Vulnerabilities](challenges/web/challenge-types/business-logic-vulnerabilities/README.md) | Advanced | Beginner → Advanced | [`s39_logic.py`](challenges/web/scripts/lab/solves/s39_logic.py) |
| 40 | [Source Code Review (White-Box Web)](challenges/web/challenge-types/source-code-review/README.md) | Advanced | Intermediate → Advanced | [`s40_review.py`](challenges/web/scripts/lab/solves/s40_review.py) |
| 41 | [Container and Deployment Misconfiguration](challenges/web/challenge-types/container-and-deployment-misconfiguration/README.md) | Advanced | Beginner → Intermediate | [`s41_git.py`](challenges/web/scripts/lab/solves/s41_git.py) |
| 42 | [Web Cryptography Mistakes](challenges/web/challenge-types/web-cryptography-mistakes/README.md) | Advanced | Intermediate → Advanced | [`s42_cbc.py`](challenges/web/scripts/lab/solves/s42_cbc.py) |

## Planned types (other categories)
- **cryptography:** Caesar, Vigenère, affine, substitution, transposition, frequency analysis, known plaintext · base64, hex, binary, ASCII/Unicode, custom encodings, XOR, repeating-key XOR, bitwise transforms · AES, ECB/CBC/CTR/GCM, DES/3DES, ChaCha20, RSA, Diffie-Hellman, ECC, hashes, HMAC, signatures, password hashing, padding · weak RSA parameters, shared primes, small exponent, common modulus, Wiener, Håstad broadcast, factoring, discrete logs, weak RNG, PRNG prediction, LFSR, timing/side channels, nonce reuse, padding oracle, length extension, collisions, chosen plaintext/ciphertext.
- **pwn:** ELF/registers/calling conventions/stack & heap/memory layout · stack overflow, ret2win, ret2libc, ROP, format strings, integer/signedness, OOB read/write, UAF, double free, heap overflow, arbitrary read/write, races/TOCTOU, stack pivot, off-by-one, canary leaks, partial overwrites, seccomp, shellcode · NX, PIE, RELRO, canaries, ASLR, ret2csu, SROP, ORW, heap techniques, glibc specifics, GOT/PLT, kernel basics.
- **reverse-engineering:** password/key checks, custom encodings, XOR, algorithm reversing, control flow, obfuscation, packing, anti-debugging, static vs dynamic, crypto reversing, malware, Android, firmware · C/C++, Rust, Go, Java, .NET, Python, JavaScript · symbolic execution, Z3, VM obfuscation, bytecode, anti-VM, self-modifying code, protocols, licence checks, game/save files, multi-stage, unpacking, hardware, WASM.
- **digital-forensics:** file signatures, metadata/EXIF, steganography, image/audio/video, documents, archives, carving, deleted files, disk images, memory, PCAP, DNS, HTTP(S), browser artifacts, Windows/Linux/auth logs, timelines, email, registry, malware traces, SQLite, cloud/app logs, Git history, unusual formats.
- **osint:** usernames, emails, domains, DNS, IPs, reverse image search, geolocation, landmarks, maps/satellite, social media, archives, WHOIS, certificate transparency, search operators, public documents, metadata, GitHub/code, lawful breach-data puzzles, organisations, timelines, identity correlation, source verification.
- **misc:** programming, algorithms, maths/number theory/combinatorics/probability, QR/barcodes, Unicode tricks, esoteric languages, image/audio/video puzzles, file-format puzzles, blockchain, Docker, Git history, network configuration, data transformation, multi-stage puzzles, locked archives, hidden text, stego puzzles, unfamiliar challenges.

## Challenge archive
Records live at `challenges/<category>/challenge-types/<type>/<challenge-name-event-year>/writeup.md` (template: [CHALLENGE_TEMPLATE.md](CHALLENGE_TEMPLATE.md)). Before adding one, search this table and the folder, and update an existing record instead of duplicating it.

| Competition | Year | Challenge | Category | Type | Status | Record |
|---|---|---|---|---|---|---|
| (no records yet) | | | | | | |

### Reported but not yet recorded (no notes or files in the repo yet)
Create these records when someone provides the notes or authorised files. Don't reconstruct details from memory.

| Competition | Year | Challenge | Category | Likely type | Reported status |
|---|---|---|---|---|---|
| CNCC-2026 | 2026 | IndigoNotes (SvelteKit + MongoDB) | web | nosql-injection + mass-assignment | solved |
| CNCC-2026 | 2026 | Cambodian cyclist | osint | image-geolocation | partial |
| auppCTF | 2026 | angrybird (100 transform functions) | reverse-engineering | algorithm-reversing | solved |
| auppCTF | 2026 | PCAP with HTTP file + stego PNG | digital-forensics | pcap-analysis | attempted |
| unknown | 2026 | pip-package code execution | web | code-execution / supply-chain | unknown |
| unknown | 2026 | hash / impostor puzzle | cryptography | hash-functions | unsolved |
