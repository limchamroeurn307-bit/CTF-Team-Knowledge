# Knowledge Index

Layout (same for every category): `challenges/<category>/challenge-types/<type>/README.md` (type guide) and `.../<type>/<challenge-name-event-year>/writeup.md` (real challenge); `challenges/<category>/tools/README.md` (triage + tool notes); `challenges/<category>/scripts/` (tested scripts + `lab/` with `EXERCISES.md`). Shared workflow, competition and training guidance: [challenges/shared/README.md](challenges/shared/README.md). **Which script for which task:** see each category's `scripts/README.md` ("Pick the right script") and the summary in the [README](README.md#which-script-for-which-task).

## Categories
| Category | Owner | Type guides | Tools | Scripts | Lab / practice |
|---|---|---|---|---|---|
| web | P4 | 42 | [tools](challenges/web/tools/README.md) | [7 scripts](challenges/web/scripts/README.md) | [lab](challenges/web/scripts/lab/) 42/42 PASS · [exercises](challenges/web/scripts/lab/EXERCISES.md) |
| cryptography | P2 | 44 | [tools](challenges/cryptography/tools/README.md) | [2 scripts](challenges/cryptography/scripts/README.md) | [lab](challenges/cryptography/scripts/lab/) 44/44 PASS · [exercises](challenges/cryptography/scripts/lab/EXERCISES.md) |
| pwn | P3 | 22 | [tools](challenges/pwn/tools/README.md) | [3 scripts](challenges/pwn/scripts/README.md) | [lab](challenges/pwn/scripts/lab/) 21/21 PASS · [exercises](challenges/pwn/scripts/lab/EXERCISES.md) |
| reverse-engineering | P1 | 22 | [tools](challenges/reverse-engineering/tools/README.md) | [3 scripts](challenges/reverse-engineering/scripts/README.md) | [lab](challenges/reverse-engineering/scripts/lab/) 21/21 PASS · [exercises](challenges/reverse-engineering/scripts/lab/EXERCISES.md) |
| digital-forensics | P1 | 21 | [tools](challenges/digital-forensics/tools/README.md) | [3 scripts](challenges/digital-forensics/scripts/README.md) | [lab](challenges/digital-forensics/scripts/lab/) 21/21 PASS · [exercises](challenges/digital-forensics/scripts/lab/EXERCISES.md) |
| osint | all | 15 | [tools](challenges/osint/tools/README.md) | [3 scripts](challenges/osint/scripts/README.md) | [lab](challenges/osint/scripts/lab/) 9/9 PASS · [exercises](challenges/osint/scripts/lab/EXERCISES.md) |
| misc | all | 15 | [tools](challenges/misc/tools/README.md) | [4 scripts](challenges/misc/scripts/README.md) | [lab](challenges/misc/scripts/lab/) 14/14 PASS · [exercises](challenges/misc/scripts/lab/EXERCISES.md) |
| shared | all | — | [fundamentals](challenges/shared/README.md) | [scripts](challenges/shared/scripts/README.md) | — |

Every type guide has: Overview · Recognition · Prerequisites · Tools (incl. scripts) · Solving workflow · Worked example · Troubleshooting and advanced approaches · Quick reference. "Worked example" links to the lab solve whose code and output are copied into the guide from a verified run; *illustrative* means the method needs live internet services or a setup the lab cannot provide (e.g. a kernel VM) and was not executed.

## Type guides

### Web (42)
| # | Type guide | Group | Difficulty | Worked example |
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
### Cryptography (44)
| # | Type guide | Group | Difficulty | Worked example |
|---|---|---|---|---|
| 01 | [Caesar / ROT cipher](challenges/cryptography/challenge-types/caesar-cipher/README.md) | Classical | Beginner | [`s01_caesar.py`](challenges/cryptography/scripts/lab/solves/s01_caesar.py) |
| 02 | [Vigenère cipher](challenges/cryptography/challenge-types/vigenere-cipher/README.md) | Classical | Beginner → Intermediate | [`s02_vigenere.py`](challenges/cryptography/scripts/lab/solves/s02_vigenere.py) |
| 03 | [Affine cipher](challenges/cryptography/challenge-types/affine-cipher/README.md) | Classical | Beginner | [`s03_affine.py`](challenges/cryptography/scripts/lab/solves/s03_affine.py) |
| 04 | [Monoalphabetic substitution](challenges/cryptography/challenge-types/substitution-cipher/README.md) | Classical | Intermediate | [`s04_substitution.py`](challenges/cryptography/scripts/lab/solves/s04_substitution.py) |
| 05 | [Transposition (columnar)](challenges/cryptography/challenge-types/transposition-cipher/README.md) | Classical | Intermediate | [`s05_transposition.py`](challenges/cryptography/scripts/lab/solves/s05_transposition.py) |
| 06 | [Frequency analysis and cipher identification](challenges/cryptography/challenge-types/frequency-analysis/README.md) | Classical | Beginner → Intermediate | [`s06_frequency.py`](challenges/cryptography/scripts/lab/solves/s06_frequency.py) |
| 07 | [Known-plaintext attack (XOR with file headers)](challenges/cryptography/challenge-types/known-plaintext-attack/README.md) | Encoding / XOR | Beginner → Intermediate | [`s07_known_plaintext.py`](challenges/cryptography/scripts/lab/solves/s07_known_plaintext.py) |
| 08 | [Base64 (and nested encodings)](challenges/cryptography/challenge-types/base64-encoding/README.md) | Encoding | Beginner | [`s08_base64.py`](challenges/cryptography/scripts/lab/solves/s08_base64.py) |
| 09 | [Hexadecimal and byte order](challenges/cryptography/challenge-types/hex-encoding/README.md) | Encoding | Beginner | [`s09_hex.py`](challenges/cryptography/scripts/lab/solves/s09_hex.py) |
| 10 | [Binary (bit strings)](challenges/cryptography/challenge-types/binary-encoding/README.md) | Encoding | Beginner | [`s10_binary.py`](challenges/cryptography/scripts/lab/solves/s10_binary.py) |
| 11 | [ASCII and Unicode representations](challenges/cryptography/challenge-types/unicode-encoding/README.md) | Encoding | Beginner | [`s11_unicode.py`](challenges/cryptography/scripts/lab/solves/s11_unicode.py) |
| 12 | [Custom encodings (shuffled alphabets)](challenges/cryptography/challenge-types/custom-encoding/README.md) | Encoding | Beginner → Intermediate | [`s12_custom_encoding.py`](challenges/cryptography/scripts/lab/solves/s12_custom_encoding.py) |
| 13 | [Single-byte XOR](challenges/cryptography/challenge-types/single-byte-xor/README.md) | XOR | Beginner | [`s13_single_xor.py`](challenges/cryptography/scripts/lab/solves/s13_single_xor.py) |
| 14 | [Repeating-key XOR](challenges/cryptography/challenge-types/repeating-key-xor/README.md) | XOR | Intermediate | [`s14_repeating_xor.py`](challenges/cryptography/scripts/lab/solves/s14_repeating_xor.py) |
| 15 | [Bitwise transformation chains](challenges/cryptography/challenge-types/bitwise-transforms/README.md) | XOR | Beginner → Intermediate | [`s15_bitwise.py`](challenges/cryptography/scripts/lab/solves/s15_bitwise.py) |
| 16 | [Weak key derivation (PIN- and password-derived keys)](challenges/cryptography/challenge-types/weak-key-derivation/README.md) | Symmetric | Beginner | [`s16_pin_key.py`](challenges/cryptography/scripts/lab/solves/s16_pin_key.py) |
| 17 | [AES-ECB block cut-and-paste](challenges/cryptography/challenge-types/ecb-cut-and-paste/README.md) | Symmetric | Intermediate | [`s17_ecb_cut_paste.py`](challenges/cryptography/scripts/lab/solves/s17_ecb_cut_paste.py) |
| 18 | [Meet-in-the-middle (double encryption)](challenges/cryptography/challenge-types/meet-in-the-middle/README.md) | Symmetric | Intermediate | [`s18_meet_in_the_middle.py`](challenges/cryptography/scripts/lab/solves/s18_meet_in_the_middle.py) |
| 19 | [Stream cipher key/nonce reuse (CTR, ChaCha20)](challenges/cryptography/challenge-types/stream-nonce-reuse/README.md) | Symmetric | Beginner → Intermediate | [`s19_nonce_reuse.py`](challenges/cryptography/scripts/lab/solves/s19_nonce_reuse.py) |
| 20 | [RSA basics and small moduli](challenges/cryptography/challenge-types/rsa-small-modulus/README.md) | Public key | Beginner | [`s20_small_rsa.py`](challenges/cryptography/scripts/lab/solves/s20_small_rsa.py) |
| 21 | [Diffie-Hellman with unchecked public keys](challenges/cryptography/challenge-types/diffie-hellman-invalid-key/README.md) | Public key | Intermediate | [`s21_dh_invalid_key.py`](challenges/cryptography/scripts/lab/solves/s21_dh_invalid_key.py) |
| 22 | [Elliptic curves: singular curves](challenges/cryptography/challenge-types/elliptic-curve-singular/README.md) | Public key | Intermediate → Advanced | [`s22_singular_curve.py`](challenges/cryptography/scripts/lab/solves/s22_singular_curve.py) |
| 23 | [Password hashes: wordlists and rules](challenges/cryptography/challenge-types/password-cracking-rules/README.md) | Hashes | Beginner → Intermediate | [`s23_wordlist_rules.py`](challenges/cryptography/scripts/lab/solves/s23_wordlist_rules.py) |
| 24 | [MACs with short or truncated tags](challenges/cryptography/challenge-types/truncated-mac/README.md) | Hashes | Beginner | [`s24_truncated_mac.py`](challenges/cryptography/scripts/lab/solves/s24_truncated_mac.py) |
| 25 | [ECDSA nonce reuse](challenges/cryptography/challenge-types/ecdsa-nonce-reuse/README.md) | Public key | Intermediate | [`s25_ecdsa_nonce_reuse.py`](challenges/cryptography/scripts/lab/solves/s25_ecdsa_nonce_reuse.py) |
| 26 | [PBKDF2 and slow hashes with weak parameters](challenges/cryptography/challenge-types/slow-hash-weak-parameters/README.md) | Hashes | Beginner → Intermediate | [`s26_pbkdf2_crack.py`](challenges/cryptography/scripts/lab/solves/s26_pbkdf2_crack.py) |
| 27 | [Textbook RSA malleability (decryption oracle)](challenges/cryptography/challenge-types/rsa-malleability/README.md) | Public key | Intermediate | [`s27_rsa_malleability.py`](challenges/cryptography/scripts/lab/solves/s27_rsa_malleability.py) |
| 28 | [RSA: close primes (Fermat factorisation)](challenges/cryptography/challenge-types/rsa-fermat-factoring/README.md) | RSA attacks | Beginner → Intermediate | [`s28_fermat.py`](challenges/cryptography/scripts/lab/solves/s28_fermat.py) |
| 29 | [RSA: shared primes across keys (GCD)](challenges/cryptography/challenge-types/rsa-shared-primes/README.md) | RSA attacks | Beginner | [`s29_shared_prime.py`](challenges/cryptography/scripts/lab/solves/s29_shared_prime.py) |
| 30 | [RSA: small e without padding (cube root)](challenges/cryptography/challenge-types/rsa-small-exponent/README.md) | RSA attacks | Beginner | [`s30_small_e.py`](challenges/cryptography/scripts/lab/solves/s30_small_e.py) |
| 31 | [RSA: common modulus attack](challenges/cryptography/challenge-types/rsa-common-modulus/README.md) | RSA attacks | Intermediate | [`s31_common_modulus.py`](challenges/cryptography/scripts/lab/solves/s31_common_modulus.py) |
| 32 | [RSA: small private exponent (Wiener)](challenges/cryptography/challenge-types/rsa-wiener/README.md) | RSA attacks | Intermediate | [`s32_wiener.py`](challenges/cryptography/scripts/lab/solves/s32_wiener.py) |
| 33 | [RSA: Håstad broadcast attack](challenges/cryptography/challenge-types/rsa-hastad-broadcast/README.md) | RSA attacks | Intermediate | [`s33_hastad.py`](challenges/cryptography/scripts/lab/solves/s33_hastad.py) |
| 34 | [RSA: smooth p−1 (Pollard p−1)](challenges/cryptography/challenge-types/rsa-pollard-p-minus-1/README.md) | RSA attacks | Intermediate | [`s34_pollard_pm1.py`](challenges/cryptography/scripts/lab/solves/s34_pollard_pm1.py) |
| 35 | [Discrete log in smooth groups (Pohlig-Hellman)](challenges/cryptography/challenge-types/discrete-log-pohlig-hellman/README.md) | Discrete log | Intermediate | [`s35_pohlig_hellman.py`](challenges/cryptography/scripts/lab/solves/s35_pohlig_hellman.py) |
| 36 | [Predictable PRNG seeds (time-based)](challenges/cryptography/challenge-types/weak-prng-seed/README.md) | Randomness | Beginner → Intermediate | [`s36_time_seed.py`](challenges/cryptography/scripts/lab/solves/s36_time_seed.py) |
| 37 | [Mersenne Twister (MT19937) state recovery](challenges/cryptography/challenge-types/mersenne-twister-prediction/README.md) | Randomness | Intermediate | [`s37_mt19937.py`](challenges/cryptography/scripts/lab/solves/s37_mt19937.py) |
| 38 | [LFSR keystreams (Berlekamp-Massey)](challenges/cryptography/challenge-types/lfsr-keystream/README.md) | Randomness | Intermediate | [`s38_lfsr.py`](challenges/cryptography/scripts/lab/solves/s38_lfsr.py) |
| 39 | [Timing side channels](challenges/cryptography/challenge-types/timing-side-channel/README.md) | Oracles & side channels | Intermediate | [`s39_timing.py`](challenges/cryptography/scripts/lab/solves/s39_timing.py) |
| 40 | [Many-time pad (keystream reuse across many messages)](challenges/cryptography/challenge-types/many-time-pad/README.md) | Symmetric | Intermediate | [`s40_many_time_pad.py`](challenges/cryptography/scripts/lab/solves/s40_many_time_pad.py) |
| 41 | [CBC padding oracle](challenges/cryptography/challenge-types/cbc-padding-oracle/README.md) | Oracles & side channels | Intermediate → Advanced | [`s41_padding_oracle.py`](challenges/cryptography/scripts/lab/solves/s41_padding_oracle.py) |
| 42 | [Hash length extension](challenges/cryptography/challenge-types/hash-length-extension/README.md) | Hashes | Intermediate | [`s42_length_extension.py`](challenges/cryptography/scripts/lab/solves/s42_length_extension.py) |
| 43 | [Hash collisions and the birthday bound](challenges/cryptography/challenge-types/hash-collisions-birthday/README.md) | Hashes | Beginner → Intermediate | [`s43_birthday.py`](challenges/cryptography/scripts/lab/solves/s43_birthday.py) |
| 44 | [ECB byte-at-a-time (chosen-plaintext)](challenges/cryptography/challenge-types/ecb-byte-at-a-time/README.md) | Oracles & side channels | Intermediate | [`s44_ecb_byte_at_a_time.py`](challenges/cryptography/scripts/lab/solves/s44_ecb_byte_at_a_time.py) |
### PWN (22)
| # | Type guide | Group | Difficulty | Worked example |
|---|---|---|---|---|
| 01 | [ret2win (stack overflow to a win function)](challenges/pwn/challenge-types/ret2win/README.md) | Stack | Beginner | [`s01_ret2win.py`](challenges/pwn/scripts/lab/solves/s01_ret2win.py) |
| 02 | [Stack variable overwrite](challenges/pwn/challenge-types/stack-variable-overwrite/README.md) | Stack | Beginner | [`s02_variable_overwrite.py`](challenges/pwn/scripts/lab/solves/s02_variable_overwrite.py) |
| 03 | [Shellcode injection](challenges/pwn/challenge-types/shellcode-injection/README.md) | Stack | Beginner → Intermediate | [`s03_shellcode.py`](challenges/pwn/scripts/lab/solves/s03_shellcode.py) |
| 04 | [Format string vulnerabilities](challenges/pwn/challenge-types/format-string/README.md) | Format string | Beginner → Advanced | [`s04_format_string.py`](challenges/pwn/scripts/lab/solves/s04_format_string.py) |
| 05 | [ret2libc (leak libc, return to system)](challenges/pwn/challenge-types/ret2libc/README.md) | ROP | Intermediate | [`s05_ret2libc.py`](challenges/pwn/scripts/lab/solves/s05_ret2libc.py) |
| 06 | [ROP chains (ret2syscall)](challenges/pwn/challenge-types/rop-chains/README.md) | ROP | Intermediate | [`s06_rop_chain.py`](challenges/pwn/scripts/lab/solves/s06_rop_chain.py) |
| 07 | [Integer overflow and signedness bugs](challenges/pwn/challenge-types/integer-overflow/README.md) | Memory errors | Beginner → Intermediate | [`s07_integer_overflow.py`](challenges/pwn/scripts/lab/solves/s07_integer_overflow.py) |
| 08 | [Stack canary bypass](challenges/pwn/challenge-types/stack-canary-bypass/README.md) | Mitigations | Intermediate | [`s08_canary_bypass.py`](challenges/pwn/scripts/lab/solves/s08_canary_bypass.py) |
| 09 | [Heap use-after-free (UAF)](challenges/pwn/challenge-types/heap-use-after-free/README.md) | Heap | Beginner → Intermediate | [`s09_use_after_free.py`](challenges/pwn/scripts/lab/solves/s09_use_after_free.py) |
| 10 | [Heap double free (tcache dup)](challenges/pwn/challenge-types/heap-double-free/README.md) | Heap | Intermediate | [`s10_double_free.py`](challenges/pwn/scripts/lab/solves/s10_double_free.py) |
| 11 | [Tcache poisoning (arbitrary allocation)](challenges/pwn/challenge-types/tcache-poisoning/README.md) | Heap | Intermediate → Advanced | [`s11_tcache_poisoning.py`](challenges/pwn/scripts/lab/solves/s11_tcache_poisoning.py) |
| 12 | [Heap overflow (adjacent chunk corruption)](challenges/pwn/challenge-types/heap-overflow/README.md) | Heap | Beginner → Intermediate | [`s12_heap_overflow.py`](challenges/pwn/scripts/lab/solves/s12_heap_overflow.py) |
| 13 | [Defeating PIE with a leak](challenges/pwn/challenge-types/pie-leak/README.md) | Mitigations | Intermediate | [`s13_pie_leak.py`](challenges/pwn/scripts/lab/solves/s13_pie_leak.py) |
| 14 | [Partial overwrite (PIE without a leak)](challenges/pwn/challenge-types/partial-overwrite/README.md) | Mitigations | Intermediate | [`s14_partial_overwrite.py`](challenges/pwn/scripts/lab/solves/s14_partial_overwrite.py) |
| 15 | [GOT overwrite](challenges/pwn/challenge-types/got-overwrite/README.md) | Format string | Intermediate | [`s15_got_overwrite.py`](challenges/pwn/scripts/lab/solves/s15_got_overwrite.py) |
| 16 | [Stack pivot (leave; ret)](challenges/pwn/challenge-types/stack-pivot/README.md) | ROP | Intermediate → Advanced | [`s16_stack_pivot.py`](challenges/pwn/scripts/lab/solves/s16_stack_pivot.py) |
| 17 | [Off-by-one errors](challenges/pwn/challenge-types/off-by-one/README.md) | Memory errors | Beginner | [`s17_off_by_one.py`](challenges/pwn/scripts/lab/solves/s17_off_by_one.py) |
| 18 | [seccomp sandboxes and ORW shellcode](challenges/pwn/challenge-types/seccomp-orw/README.md) | Shellcode | Intermediate | [`s18_seccomp_orw.py`](challenges/pwn/scripts/lab/solves/s18_seccomp_orw.py) |
| 19 | [Sigreturn-oriented programming (SROP)](challenges/pwn/challenge-types/srop/README.md) | ROP | Intermediate → Advanced | [`s19_srop.py`](challenges/pwn/scripts/lab/solves/s19_srop.py) |
| 20 | [ret2dlresolve](challenges/pwn/challenge-types/ret2dlresolve/README.md) | ROP | Advanced | [`s20_ret2dlresolve.py`](challenges/pwn/scripts/lab/solves/s20_ret2dlresolve.py) |
| 21 | [Race conditions (TOCTOU)](challenges/pwn/challenge-types/race-condition-toctou/README.md) | Logic | Intermediate | [`s21_toctou_race.py`](challenges/pwn/scripts/lab/solves/s21_toctou_race.py) |
| – | [Linux kernel exploitation basics](challenges/pwn/challenge-types/kernel-exploitation-basics/README.md) | Kernel | Advanced | illustrative |
### Reverse engineering (22)
| # | Type guide | Group | Difficulty | Worked example |
|---|---|---|---|---|
| 01 | [Static string analysis (hard-coded passwords)](challenges/reverse-engineering/challenge-types/static-string-analysis/README.md) | Static analysis | Beginner | [`s01_password.py`](challenges/reverse-engineering/scripts/lab/solves/s01_password.py) |
| 02 | [XOR-encoded checks](challenges/reverse-engineering/challenge-types/xor-encoded-check/README.md) | Static analysis | Beginner | [`s02_xor_check.py`](challenges/reverse-engineering/scripts/lab/solves/s02_xor_check.py) |
| 03 | [Algorithm reversing (invertible transforms)](challenges/reverse-engineering/challenge-types/algorithm-reversing/README.md) | Static analysis | Beginner → Intermediate | [`s03_algorithm.py`](challenges/reverse-engineering/scripts/lab/solves/s03_algorithm.py) |
| 04 | [Constraint solving with z3](challenges/reverse-engineering/challenge-types/constraint-solving-z3/README.md) | Static analysis | Intermediate | [`s04_constraints.py`](challenges/reverse-engineering/scripts/lab/solves/s04_constraints.py) |
| 05 | [Python bytecode (.pyc) reversing](challenges/reverse-engineering/challenge-types/python-bytecode/README.md) | Language-specific | Beginner → Intermediate | [`s05_bytecode.py`](challenges/reverse-engineering/scripts/lab/solves/s05_bytecode.py) |
| 06 | [Anti-debugging](challenges/reverse-engineering/challenge-types/anti-debugging/README.md) | Dynamic analysis | Intermediate | [`s06_antidebug.py`](challenges/reverse-engineering/scripts/lab/solves/s06_antidebug.py) |
| 07 | [Packed binaries (UPX and friends)](challenges/reverse-engineering/challenge-types/packed-binaries/README.md) | Obfuscation | Beginner → Advanced | [`s07_packed.py`](challenges/reverse-engineering/scripts/lab/solves/s07_packed.py) |
| 08 | [Dynamic analysis with gdb](challenges/reverse-engineering/challenge-types/dynamic-analysis-gdb/README.md) | Dynamic analysis | Beginner → Intermediate | [`s08_runtime.py`](challenges/reverse-engineering/scripts/lab/solves/s08_runtime.py) |
| 09 | [Go binaries](challenges/reverse-engineering/challenge-types/go-binaries/README.md) | Language-specific | Intermediate | [`s09_go_binary.py`](challenges/reverse-engineering/scripts/lab/solves/s09_go_binary.py) |
| 10 | [Rust binaries](challenges/reverse-engineering/challenge-types/rust-binaries/README.md) | Language-specific | Intermediate | [`s10_rust_binary.py`](challenges/reverse-engineering/scripts/lab/solves/s10_rust_binary.py) |
| 11 | [Java bytecode and Android apps](challenges/reverse-engineering/challenge-types/java-and-android/README.md) | Language-specific | Beginner → Intermediate | [`s11_java_bytecode.py`](challenges/reverse-engineering/scripts/lab/solves/s11_java_bytecode.py) |
| 12 | [JavaScript obfuscation](challenges/reverse-engineering/challenge-types/javascript-obfuscation/README.md) | Language-specific | Beginner → Intermediate | [`s12_javascript_obfuscation.py`](challenges/reverse-engineering/scripts/lab/solves/s12_javascript_obfuscation.py) |
| 13 | [WebAssembly (WASM)](challenges/reverse-engineering/challenge-types/webassembly/README.md) | Language-specific | Intermediate | [`s13_webassembly.py`](challenges/reverse-engineering/scripts/lab/solves/s13_webassembly.py) |
| 14 | [Custom VMs and bytecode](challenges/reverse-engineering/challenge-types/custom-vm-bytecode/README.md) | Obfuscation | Intermediate → Advanced | [`s14_custom_vm.py`](challenges/reverse-engineering/scripts/lab/solves/s14_custom_vm.py) |
| 15 | [Symbolic execution with angr](challenges/reverse-engineering/challenge-types/symbolic-execution-angr/README.md) | Automation | Intermediate | [`s15_symbolic_execution.py`](challenges/reverse-engineering/scripts/lab/solves/s15_symbolic_execution.py) |
| 16 | [Anti-VM and environment checks](challenges/reverse-engineering/challenge-types/anti-vm-environment-checks/README.md) | Dynamic analysis | Beginner → Intermediate | [`s16_anti_vm.py`](challenges/reverse-engineering/scripts/lab/solves/s16_anti_vm.py) |
| 17 | [Self-modifying code](challenges/reverse-engineering/challenge-types/self-modifying-code/README.md) | Obfuscation | Intermediate | [`s17_self_modifying_code.py`](challenges/reverse-engineering/scripts/lab/solves/s17_self_modifying_code.py) |
| 18 | [Network protocol reversing](challenges/reverse-engineering/challenge-types/network-protocol-reversing/README.md) | Dynamic analysis | Intermediate | [`s18_network_protocol.py`](challenges/reverse-engineering/scripts/lab/solves/s18_network_protocol.py) |
| 19 | [Firmware analysis](challenges/reverse-engineering/challenge-types/firmware-analysis/README.md) | Embedded | Beginner → Intermediate | [`s19_firmware.py`](challenges/reverse-engineering/scripts/lab/solves/s19_firmware.py) |
| 20 | [Game and save-file reversing](challenges/reverse-engineering/challenge-types/game-save-files/README.md) | File formats | Beginner → Intermediate | [`s20_game_save.py`](challenges/reverse-engineering/scripts/lab/solves/s20_game_save.py) |
| 21 | [Malware-style config extraction](challenges/reverse-engineering/challenge-types/malware-config-extraction/README.md) | Malware analysis | Intermediate | [`s21_malware_config.py`](challenges/reverse-engineering/scripts/lab/solves/s21_malware_config.py) |
| – | [.NET reversing](challenges/reverse-engineering/challenge-types/dotnet-reversing/README.md) | Language-specific | Beginner → Intermediate | illustrative |
### Digital forensics (21)
| # | Type guide | Group | Difficulty | Worked example |
|---|---|---|---|---|
| 01 | [File signatures and repairing headers](challenges/digital-forensics/challenge-types/file-signatures/README.md) | Files | Beginner | [`s01_file_signatures.py`](challenges/digital-forensics/scripts/lab/solves/s01_file_signatures.py) |
| 02 | [Metadata analysis (EXIF and document properties)](challenges/digital-forensics/challenge-types/metadata-analysis/README.md) | Files | Beginner | [`s02_metadata.py`](challenges/digital-forensics/scripts/lab/solves/s02_metadata.py) |
| 03 | [LSB steganography in images](challenges/digital-forensics/challenge-types/lsb-steganography/README.md) | Steganography | Beginner → Intermediate | [`s03_lsb.py`](challenges/digital-forensics/scripts/lab/solves/s03_lsb.py) |
| 04 | [Embedded and appended files (carving)](challenges/digital-forensics/challenge-types/embedded-files/README.md) | Files | Beginner | [`s04_embedded.py`](challenges/digital-forensics/scripts/lab/solves/s04_embedded.py) |
| 05 | [PCAP analysis: HTTP traffic](challenges/digital-forensics/challenge-types/pcap-http-analysis/README.md) | Network | Beginner → Intermediate | [`s05_pcap_http.py`](challenges/digital-forensics/scripts/lab/solves/s05_pcap_http.py) |
| 06 | [DNS exfiltration and covert channels](challenges/digital-forensics/challenge-types/dns-exfiltration/README.md) | Network | Intermediate | [`s06_dns_exfil.py`](challenges/digital-forensics/scripts/lab/solves/s06_dns_exfil.py) |
| 07 | [Password-protected archives](challenges/digital-forensics/challenge-types/archive-password-cracking/README.md) | Files | Beginner | [`s07_zip_password.py`](challenges/digital-forensics/scripts/lab/solves/s07_zip_password.py) |
| 08 | [Browser artifacts (SQLite history)](challenges/digital-forensics/challenge-types/browser-artifacts/README.md) | System artifacts | Beginner → Intermediate | [`s08_sqlite_history.py`](challenges/digital-forensics/scripts/lab/solves/s08_sqlite_history.py) |
| 09 | [Log analysis (authentication logs)](challenges/digital-forensics/challenge-types/log-analysis/README.md) | System artifacts | Beginner | [`s09_log_analysis.py`](challenges/digital-forensics/scripts/lab/solves/s09_log_analysis.py) |
| 10 | [Git history forensics](challenges/digital-forensics/challenge-types/git-history-forensics/README.md) | System artifacts | Beginner | [`s10_git_history.py`](challenges/digital-forensics/scripts/lab/solves/s10_git_history.py) |
| 11 | [Memory forensics](challenges/digital-forensics/challenge-types/memory-forensics/README.md) | Memory | Beginner → Advanced | [`s11_memory_strings.py`](challenges/digital-forensics/scripts/lab/solves/s11_memory_strings.py) |
| 12 | [Disk images and deleted files](challenges/digital-forensics/challenge-types/disk-image-deleted-files/README.md) | Filesystems | Beginner → Intermediate | [`s12_deleted_files.py`](challenges/digital-forensics/scripts/lab/solves/s12_deleted_files.py) |
| 13 | [Windows registry artifacts](challenges/digital-forensics/challenge-types/windows-registry/README.md) | Windows artifacts | Beginner → Intermediate | [`s13_registry_userassist.py`](challenges/digital-forensics/scripts/lab/solves/s13_registry_userassist.py) |
| 14 | [Windows event logs](challenges/digital-forensics/challenge-types/windows-event-logs/README.md) | Windows artifacts | Beginner → Intermediate | [`s14_windows_event_logs.py`](challenges/digital-forensics/scripts/lab/solves/s14_windows_event_logs.py) |
| 15 | [Email analysis (headers and attachments)](challenges/digital-forensics/challenge-types/email-analysis/README.md) | Files | Beginner | [`s15_email_headers.py`](challenges/digital-forensics/scripts/lab/solves/s15_email_headers.py) |
| 16 | [Audio steganography and spectrograms](challenges/digital-forensics/challenge-types/audio-steganography/README.md) | Steganography | Beginner → Intermediate | [`s16_audio_steganography.py`](challenges/digital-forensics/scripts/lab/solves/s16_audio_steganography.py) |
| 17 | [PDF forensics](challenges/digital-forensics/challenge-types/pdf-forensics/README.md) | Files | Beginner → Intermediate | [`s17_pdf_forensics.py`](challenges/digital-forensics/scripts/lab/solves/s17_pdf_forensics.py) |
| 18 | [Office documents (OOXML and macros)](challenges/digital-forensics/challenge-types/office-documents/README.md) | Files | Beginner → Intermediate | [`s18_office_documents.py`](challenges/digital-forensics/scripts/lab/solves/s18_office_documents.py) |
| 19 | [Web server access logs](challenges/digital-forensics/challenge-types/web-server-logs/README.md) | Logs | Beginner | [`s19_web_access_logs.py`](challenges/digital-forensics/scripts/lab/solves/s19_web_access_logs.py) |
| 20 | [Cloud logs (AWS CloudTrail)](challenges/digital-forensics/challenge-types/cloud-logs/README.md) | Logs | Beginner → Intermediate | [`s20_cloud_logs.py`](challenges/digital-forensics/scripts/lab/solves/s20_cloud_logs.py) |
| 21 | [Timeline analysis](challenges/digital-forensics/challenge-types/timeline-analysis/README.md) | Filesystems | Intermediate | [`s21_timeline.py`](challenges/digital-forensics/scripts/lab/solves/s21_timeline.py) |
### OSINT (15)
| # | Type guide | Group | Difficulty | Worked example |
|---|---|---|---|---|
| 01 | [Photo geolocation from metadata (EXIF GPS)](challenges/osint/challenge-types/image-geolocation-exif/README.md) | Geolocation | Beginner | [`s01_exif_geolocation.py`](challenges/osint/scripts/lab/solves/s01_exif_geolocation.py) |
| 02 | [Code repository OSINT (commit metadata)](challenges/osint/challenge-types/code-repository-osint/README.md) | Identity | Beginner | [`s02_git_identity.py`](challenges/osint/scripts/lab/solves/s02_git_identity.py) |
| – | [Visual geolocation](challenges/osint/challenge-types/visual-geolocation/README.md) | Geolocation | Intermediate → Advanced | illustrative |
| – | [Username enumeration across platforms](challenges/osint/challenge-types/username-enumeration/README.md) | Identity | Beginner | illustrative |
| – | [Domain, DNS and WHOIS reconnaissance](challenges/osint/challenge-types/domain-dns-whois/README.md) | Infrastructure | Beginner | illustrative |
| – | [Certificate transparency](challenges/osint/challenge-types/certificate-transparency/README.md) | Infrastructure | Beginner | illustrative |
| – | [Web archives (Wayback Machine)](challenges/osint/challenge-types/web-archives/README.md) | History | Beginner | illustrative |
| 08 | [Social media investigation](challenges/osint/challenge-types/social-media-investigation/README.md) | Identity | Beginner → Intermediate | [`s08_social_media.py`](challenges/osint/scripts/lab/solves/s08_social_media.py) |
| 09 | [Email address OSINT](challenges/osint/challenge-types/email-osint/README.md) | Identity | Beginner | [`s09_email_osint.py`](challenges/osint/scripts/lab/solves/s09_email_osint.py) |
| 10 | [IP addresses and ASN lookups](challenges/osint/challenge-types/ip-asn-lookups/README.md) | Infrastructure | Beginner | [`s10_ip_asn.py`](challenges/osint/scripts/lab/solves/s10_ip_asn.py) |
| – | [Search engine operators (dorking)](challenges/osint/challenge-types/search-operators/README.md) | Search | Beginner | illustrative |
| 12 | [Public records and document metadata](challenges/osint/challenge-types/public-documents/README.md) | Documents | Beginner | [`s12_document_metadata.py`](challenges/osint/scripts/lab/solves/s12_document_metadata.py) |
| 13 | [Organisation reconnaissance](challenges/osint/challenge-types/organisation-recon/README.md) | Organisations | Beginner | [`s13_organisation_recon.py`](challenges/osint/scripts/lab/solves/s13_organisation_recon.py) |
| 14 | [Chronolocation (when was it taken?)](challenges/osint/challenge-types/chronolocation/README.md) | Geolocation | Intermediate | [`s14_chronolocation.py`](challenges/osint/scripts/lab/solves/s14_chronolocation.py) |
| 15 | [Source verification (finding the original)](challenges/osint/challenge-types/source-verification/README.md) | Verification | Beginner → Intermediate | [`s15_source_verification.py`](challenges/osint/scripts/lab/solves/s15_source_verification.py) |
### Misc (15)
| # | Type guide | Group | Difficulty | Worked example |
|---|---|---|---|---|
| 01 | [Encoding chains (data transformation)](challenges/misc/challenge-types/encoding-chains/README.md) | Data | Beginner → Intermediate | [`s01_encoding_chain.py`](challenges/misc/scripts/lab/solves/s01_encoding_chain.py) |
| 02 | [QR codes and barcodes](challenges/misc/challenge-types/qr-and-barcodes/README.md) | Images | Beginner | [`s02_qr.py`](challenges/misc/scripts/lab/solves/s02_qr.py) |
| 03 | [Esoteric programming languages](challenges/misc/challenge-types/esoteric-languages/README.md) | Code | Beginner | [`s03_brainfuck.py`](challenges/misc/scripts/lab/solves/s03_brainfuck.py) |
| 04 | [Programming challenges (scripted interaction)](challenges/misc/challenge-types/programming-challenges/README.md) | Code | Beginner → Intermediate | [`s04_fast_math.py`](challenges/misc/scripts/lab/solves/s04_fast_math.py) |
| 05 | [Unicode tricks and zero-width steganography](challenges/misc/challenge-types/unicode-steganography/README.md) | Data | Beginner → Intermediate | [`s05_zero_width.py`](challenges/misc/scripts/lab/solves/s05_zero_width.py) |
| 06 | [Python jails (pyjail escapes)](challenges/misc/challenge-types/python-jail/README.md) | Code | Intermediate → Advanced | [`s06_pyjail.py`](challenges/misc/scripts/lab/solves/s06_pyjail.py) |
| 07 | [Morse code in audio](challenges/misc/challenge-types/morse-code-audio/README.md) | Audio | Beginner | [`s07_morse_audio.py`](challenges/misc/scripts/lab/solves/s07_morse_audio.py) |
| 08 | [DTMF (telephone keypad tones)](challenges/misc/challenge-types/dtmf-tones/README.md) | Audio | Beginner | [`s08_dtmf.py`](challenges/misc/scripts/lab/solves/s08_dtmf.py) |
| – | [SSTV (slow-scan television) audio](challenges/misc/challenge-types/sstv-images/README.md) | Audio | Beginner | illustrative |
| 10 | [Blockchain: smart contract storage and bytecode](challenges/misc/challenge-types/smart-contract-storage/README.md) | Blockchain | Beginner → Intermediate | [`s10_smart_contract_storage.py`](challenges/misc/scripts/lab/solves/s10_smart_contract_storage.py) |
| 11 | [Docker image layers](challenges/misc/challenge-types/docker-image-layers/README.md) | Containers | Beginner | [`s11_docker_layers.py`](challenges/misc/scripts/lab/solves/s11_docker_layers.py) |
| 12 | [Algorithmic programming challenges](challenges/misc/challenge-types/algorithmic-challenges/README.md) | Code | Beginner → Intermediate | [`s12_algorithmic_maze.py`](challenges/misc/scripts/lab/solves/s12_algorithmic_maze.py) |
| 13 | [Maths and number theory puzzles](challenges/misc/challenge-types/maths-number-theory/README.md) | Maths | Beginner → Intermediate | [`s13_number_theory.py`](challenges/misc/scripts/lab/solves/s13_number_theory.py) |
| 14 | [Network device configuration analysis](challenges/misc/challenge-types/network-configuration/README.md) | Networks | Beginner | [`s14_network_config.py`](challenges/misc/scripts/lab/solves/s14_network_config.py) |
| 15 | [Multi-stage puzzles](challenges/misc/challenge-types/multi-stage-puzzles/README.md) | Data | Beginner → Intermediate | [`s15_multi_stage.py`](challenges/misc/scripts/lab/solves/s15_multi_stage.py) |

## Planned types (not written yet)
Type folders are created only when their guide is written (no empty folders). Every type planned at the start is now written; add new ideas here as `- **category:** type, type`.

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
