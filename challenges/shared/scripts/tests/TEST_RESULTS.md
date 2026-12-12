# Toolkit Test Results

- Run: 2026-12-12 04:00 UTC
- Python 3.13.18 on Linux
- **57/57 checks passed**

| Script | Check | Result | Last output line |
|---|---|---|---|
| `shared/file_triage.py` | magic bytes + extension mismatch | PASS | `   next     : forensics: pngcheck, zsteg, exiftool, check data after IEND` |
| `shared/file_triage.py` | ELF detection | PASS | `   next     : rev/pwn: checksec, file, strings, Ghidra` |
| `shared/flag_search.py` | plain flag in appended data | PASS | `/tmp/tmpe7v2dz3z/image.jpg:0x32  [plain]  FLAG{appended_zip}` |
| `shared/flag_search.py` | xor / base64 / utf16 / rot13 | PASS | `/tmp/tmpe7v2dz3z/blob.bin:0x71  [rot13]  FLAG{rot_thirteen}` |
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
| `cryptography/classic_solver.py` | Caesar ranked by chi-squared | PASS | `The flag is FLAG{rotate_and_read}` |
| `cryptography/classic_solver.py` | Vigenere key + plaintext | PASS | `Every team that plays capture the flag learns the same lesson sooner or later. The fastest solver is not the p` |
| `cryptography/classic_solver.py` | affine brute force | PASS | `LNSU{hio_nchhcpy_lmr_hdc_nmfc}` |
| `cryptography/classic_solver.py` | cipher family guess (transposition) | PASS | `guess: English letter counts unchanged -> TRANSPOSITION (or plaintext)` |
| `cryptography/xor_breaker.py` | single-byte XOR | PASS | `FLAG: FLAG{one_byte_two_hundred_fifty_six_tries}` |
| `cryptography/xor_breaker.py` | repeating-key XOR (shortest size) | PASS | `FLAG: FLAG{hamming_distance_finds_keysize}` |
| `cryptography/xor_breaker.py` | known-plaintext PNG header | PASS | `FLAG: FLAG{png_header_gives_the_key}` |
| `pwn/pwn_triage.py` | triage: win() + ret2win tip | PASS | `       overflow + return to win -> challenges/pwn/challenge-types/ret2win/` |
| `pwn/pwn_triage.py` | triage: static -> rop-chains | PASS | `next:  static: gadgets galore -> ROP to execve / SROP -> challenges/pwn/challenge-types/rop-chains/` |
| `pwn/find_offset.py` | static offset (lea rbp-0x40 -> 72) | PASS | `  offset to saved rbp: 64   offset to return address: 72` |
| `pwn/exploit_template.py` | generated exploit compiles | PASS | `py_compile` |
| `reverse-engineering/re_triage.py` | triage: password string + strcmp | PASS | `next:     comparison function -> challenges/reverse-engineering/challenge-types/dynamic-analysis-gdb/ or chall` |
| `reverse-engineering/re_triage.py` | triage: UPX detected | PASS | `          stripped: find main via __libc_start_main's first argument; dynamic analysis -> challenges/reverse-e` |
| `reverse-engineering/re_triage.py` | triage: ptrace anti-debug | PASS | `          ptrace -> challenges/reverse-engineering/challenge-types/anti-debugging/` |
| `reverse-engineering/pyc_dump.py` | pyc constants + version | PASS | `      consts: [11, 256]` |
| `reverse-engineering/gdb_peek.py` | gdb reads memcmp argument | PASS | `0x7fffffff99d0:	"FLAG{breakpoints_see_everything}"` |
| `digital-forensics/stego_check.py` | LSB text in red channel | PASS | `  (only variants that look like text are shown)` |
| `digital-forensics/stego_check.py` | EXIF comment flag | PASS | `  (only variants that look like text are shown)` |
| `digital-forensics/stego_check.py` | appended ZIP detected | PASS | `  (only variants that look like text are shown)` |
| `digital-forensics/carve.py` | carve: ZIP at offset | PASS | `  wrote /tmp/tmpe7v2dz3z/carved/00001f0e.zip (166 bytes)` |
| `digital-forensics/pcap_summary.py` | pcap: HTTP request list | PASS | `  none (compressed/encoded payloads need exporting first)` |
| `digital-forensics/pcap_summary.py` | pcap: DNS exfil labels flagged | PASS | `  none (compressed/encoded payloads need exporting first)` |
| `misc/qr_decode.py` | QR inverted then decoded | PASS | `/tmp/tmpe7v2dz3z/misc/02/badge.png: [inverted] QRCODE: FLAG{invert_then_scan}` |
| `misc/esolang.py` | Brainfuck run | PASS | `output: FLAG{plus_minus_brackets_and_dots}` |
| `misc/zero_width.py` | zero-width bits decoded | PASS | `U+200C=0, U+200B=1 -> b'\xb9\xb3\xbe\xb8\x84\x96\x91\x89\x96\x8c\x96\x9d\x93\x9a\xa0\x96\x91\x94\xa0\x96\x91\x` |
| `misc/nc_solver_template.py` | generated solver compiles | PASS | `py_compile` |
| `osint/exif_gps.py` | GPS decimal + nearest place | PASS | `  near:     3308 m  Ta Prohm` |
| `osint/username_variants.py` | username variants | PASS | `    https://www.facebook.com/keo_dara` |
| `osint/evidence_logger.py` | evidence log with sha256 | PASS | `/ 1 / 2026-12-12 04:00:42Z / https://example.org/x / handle in footer /  / /tmp/tmpe7v2dz3z/osint/01/gazetteer` |
| `web/http_inspector.py` | cookies decoded + hints | PASS | `      decoded: base64 -> {"user": "guest", "is_admin": false}` |
| `web/http_inspector.py` | comments + flag in HTML | PASS | `   FLAG{comments_ship_to_production}` |
| `web/http_inspector.py` | pickle cookie detected | PASS | `      decoded: Python pickle (protocol 4): possible insecure deserialization` |
| `web/directory_enum_helper.py` | 403 dir found, recursion, extension | PASS | `[i] done: 4 hit(s)` |
| `web/response_analyzer.py` | SQLi differential | PASS | `    200      15    -17      1   0.00s  LEN     "wid' -- -"` |
| `web/response_analyzer.py` | SSTI reflection/eval visible | PASS | `    200      18     -1      2   0.00s  LEN     '{{7*7}}'` |
| `web/blind_extractor.py` | blind extraction (sqlite) | PASS | `[i] 165 requests in 0.3s` |
| `web/jwt_inspector.py` | jwt decode | PASS | `  ! no exp claim: token never expires` |
| `web/jwt_inspector.py` | jwt crack | PASS | `[+] secret found after 4 candidates (0.0s): sunshine` |
| `web/jwt_inspector.py` | jwt forge | PASS | `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJndWVzdCIsInJvbGUiOiJhZG1pbiIsImlhdCI6MTc5NzA0ODA0NH0.B94thOEoz` |
| `web/jwt_inspector.py` | forged token accepted by server | PASS | `{"flag":"FLAG{weak_hmac_secret_cracked}"}` |
| `web/source_mapper.py` | crawl: forms, JS endpoints, comments | PASS | `  flag @ http://localhost:5000/about: FLAG{comments_ship_to_production}` |
| `web/git_dumper.py` | git dump + history | PASS | `[i] next: cd /tmp/tmpe7v2dz3z/dumped && git log -p --all   /   git show <sha>   /   git fsck --lost-found` |
| `web/git_dumper.py` | secret recovered from history | PASS | `git log -p` |
