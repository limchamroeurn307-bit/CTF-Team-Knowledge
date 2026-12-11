# Toolkit Test Results

- Run: 2026-12-11 16:26 UTC
- Python 3.13.18 on Linux
- **28/28 checks passed**

| Script | Check | Result | Last output line |
|---|---|---|---|
| `shared/file_triage.py` | magic bytes + extension mismatch | PASS | `   next     : forensics: pngcheck, zsteg, exiftool, check data after IEND` |
| `shared/file_triage.py` | ELF detection | PASS | `   next     : rev/pwn: checksec, file, strings, Ghidra` |
| `shared/flag_search.py` | plain flag in appended data | PASS | `/tmp/tmp9gk27apa/image.jpg:0x32  [plain]  FLAG{appended_zip}` |
| `shared/flag_search.py` | xor / base64 / utf16 / rot13 | PASS | `/tmp/tmp9gk27apa/blob.bin:0x71  [rot13]  FLAG{rot_thirteen}` |
| `shared/flag_search.py` | stdin input | PASS | `<stdin>:0x2  [plain]  FLAG{from_stdin}` |
| `shared/hash_identifier.py` | md5 identified | PASS | `   - MD5  (also: NTLM, MD4, LM)                    hashcat -m 0 (NTLM: 1000) john --format=raw-md5 / nt` |
| `shared/hash_identifier.py` | bcrypt identified | PASS | `   - bcrypt                                        hashcat -m 3200           john --format=bcrypt` |
| `shared/hash_identifier.py` | sha256 cracked from wordlist | PASS | `   CRACKED [sha256]: sunshine` |
| `shared/strings_analyzer.py` | categorised strings | PASS | `  0x00000039  GCC: (Ubuntu 13.2.0) 13.2.0` |
| `shared/encoding_detector.py` | base64 -> hex chain | PASS | `[+] flag-like: FLAG{hex_in_base64}` |
| `shared/encoding_detector.py` | base64 -> gzip chain | PASS | `[+] flag-like: FLAG{gzip_layer}` |
| `shared/encoding_detector.py` | binary | PASS | `[+] flag-like: FLAG{bin}` |
| `shared/encoding_detector.py` | morse | PASS | `layer  1 [morse         ] SOS HELP` |
| `shared/encoding_detector.py` | plain words are NOT decoded | PASS | `no known encoding recognised (could be encryption, a custom alphabet, or XOR: try crypto/xor_solver or CyberCh` |
| `web/http_inspector.py` | cookies decoded + hints | PASS | `      decoded: base64 -> {"user": "guest", "is_admin": false}` |
| `web/http_inspector.py` | comments + flag in HTML | PASS | `   FLAG{comments_ship_to_production}` |
| `web/http_inspector.py` | pickle cookie detected | PASS | `      decoded: Python pickle (protocol 4): possible insecure deserialization` |
| `web/directory_enum_helper.py` | 403 dir found, recursion, extension | PASS | `[i] done: 4 hit(s)` |
| `web/response_analyzer.py` | SQLi differential | PASS | `    200      15    -17      1   0.00s  LEN     "wid' -- -"` |
| `web/response_analyzer.py` | SSTI reflection/eval visible | PASS | `    200      18     -1      2   0.00s  LEN     '{{7*7}}'` |
| `web/blind_extractor.py` | blind extraction (sqlite) | PASS | `[i] 165 requests in 0.3s` |
| `web/jwt_inspector.py` | jwt decode | PASS | `  ! no exp claim: token never expires` |
| `web/jwt_inspector.py` | jwt crack | PASS | `[+] secret found after 4 candidates (0.0s): sunshine` |
| `web/jwt_inspector.py` | jwt forge | PASS | `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJndWVzdCIsInJvbGUiOiJhZG1pbiIsImlhdCI6MTc5NzAwNjM2NH0.q_BYm6nTh` |
| `web/jwt_inspector.py` | forged token accepted by server | PASS | `{"flag":"FLAG{weak_hmac_secret_cracked}"}` |
| `web/source_mapper.py` | crawl: forms, JS endpoints, comments | PASS | `  flag @ http://localhost:5000/about: FLAG{comments_ship_to_production}` |
| `web/git_dumper.py` | git dump + history | PASS | `[i] next: cd /tmp/tmp9gk27apa/dumped && git log -p --all   /   git show <sha>   /   git fsck --lost-found` |
| `web/git_dumper.py` | secret recovered from history | PASS | `git log -p` |
