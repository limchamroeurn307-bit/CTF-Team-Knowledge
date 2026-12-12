# PROJECT_STATE

_Last updated: 2026-12-12 (session 7: every category's planned types written; 181 type guides, 172 with verified Python + Kali lab solves)_

New session: read [README.md](README.md), this file and [KNOWLEDGE_INDEX.md](KNOWLEDGE_INDEX.md) first, then do the **next action** below.

## Status
Every category now has the same layout: `challenge-types/<type>/README.md` guides, `tools/README.md` (first minutes, situation → type, tool notes), `scripts/` (tested scripts, a "Pick the right script" table, and `lab/` with `EXERCISES.md`).

| Category | Type guides | Category scripts (tested) | Lab | Real challenges |
|---|---|---|---|---|
| web | 42 | 7 | 42/42 PASS | 0 |
| cryptography | 44 (classical, encodings, XOR, symmetric, hashes, public key, RSA attacks, discrete log, randomness, oracles) | 2: `classic_solver.py`, `xor_breaker.py` | 44/44 PASS | 0 |
| pwn | 22 (stack, format string, ROP, heap, PIE/RELRO bypasses, seccomp, SROP, ret2dlresolve, TOCTOU; kernel illustrative) | 3: `pwn_triage.py`, `find_offset.py`, `exploit_template.py` | 21/21 PASS | 0 |
| reverse-engineering | 22 (strings … gdb, Go, Rust, Java, JS, WASM, custom VM, angr, anti-VM, self-modifying code, protocols, firmware, save files, config extraction; .NET illustrative) | 3: `re_triage.py`, `gdb_peek.py`, `pyc_dump.py` | 21/21 PASS | 0 |
| digital-forensics | 21 (signatures … git history, memory, disk images, registry, event logs, email, audio, PDF, Office, web/cloud logs, timelines) | 3: `stego_check.py`, `carve.py`, `pcap_summary.py` | 21/21 PASS | 0 |
| osint | 15 (9 verified offline, 6 illustrative: need live services) | 3: `exif_gps.py`, `username_variants.py`, `evidence_logger.py` | 9/9 PASS | 0 |
| misc | 15 (encoding chains … python jail, Morse, DTMF, contract storage, Docker layers, algorithms, number theory, network configs, multi-stage; SSTV illustrative) | 4: `qr_decode.py`, `esolang.py`, `zero_width.py`, `nc_solver_template.py` | 14/14 PASS | 0 |
| shared | fundamentals | 5 shared scripts + lab runner, tests, maintenance | — | — |

Six team-reported challenges are listed in KNOWLEDGE_INDEX as *reported but not recorded*; they need the team's notes/files.

## Session 7 changes
Owner decision: fill every category's planned types before anything else (order: PWN → RE → forensics → misc → OSINT).
- PWN 09–21 added to the lab (`src/09_use_after_free.c` … `21_toctou_race.c`, built by `build.py`) with Python and Kali solves, all verified (21/21 + 21/21): use-after-free, double free (tcache key bypass), tcache poisoning with safe-linking, heap overflow, PIE leak, partial overwrite (4-bit brute force), GOT overwrite via format string, stack pivot, off-by-one, seccomp ORW, SROP, ret2dlresolve, TOCTOU symlink race. Guide 22 (kernel basics) is illustrative: no QEMU/kernel lab.
- Heap labs depend on the machine's glibc (verified on 2.39: tcache key check, safe-linking).
- Not run here: seccomp-tools (Ruby gem), one_gadget.
- RE 09–21 added (Go, Rust, Java bytecode, obfuscated JavaScript, hand-assembled WebAssembly, custom VM, angr, anti-VM patching, self-modifying code, custom protocol with a local service on port 62018, firmware carving, save-file CRC editing, RC4 config extraction), Python + Kali solves 21/21 + 21/21. Guide 22 (.NET) is illustrative: no .NET/Mono toolchain here. The RE lab now needs go, rustc, a JDK and node to build; angr was installed with pip (it pins capstone 5 and its own z3; all labs re-verified afterwards).
- Forensics 11–21 added (synthetic memory excerpt with UTF-16 strings, ext2 images built with mke2fs/debugfs for deleted-file recovery and mactime timelines, regedit export with ROT13 UserAssist, wevtutil-style event XML, phishing .eml, WAV with spectrogram key + LSB payload, PDF with an incremental update, XLSX with a veryHidden sheet, Nginx access log with a web shell, CloudTrail JSON), Python + Kali solves 21/21 + 21/21. Not run here: Volatility (the memory file is synthetic), RegRipper/regipy (no binary hive), python-evtx/Chainsaw (XML export instead of EVTX), oletools, plaso.
- Misc 07–15 added (Morse and DTMF WAVs, Solidity storage dump with a long private string, `docker save` image with a whiteout-deleted .env, maze service on port 61012, CRT lock, Cisco config with a type 7 password, PNG+ZIP+Morse+base32 chain), Python + Kali solves 14/14 + 14/14. Guide 09 (SSTV) is illustrative: no SSTV tools here. Not run: multimon-ng, Foundry cast, dive.
- OSINT 08–15 added around one fictional company (Lotus Trading): social media export with edit history, Gravatar email match, IP→ASN table, document metadata, website recon, shadow-based chronolocation, original-source verification; Python + Kali solves 9/9 + 9/9. Guide 11 (search operators) is illustrative. KNOWLEDGE_INDEX *Planned types* is now empty.
- Totals: 181 type guides; 172 have lab-verified Python and Kali solutions; 9 are illustrative (PWN kernel, RE .NET, misc SSTV, 6 OSINT live-service types).
- `lab_runner.py` decodes Kali-solve output with `errors="replace"`; `requirements.txt` now lists gmpy2 and sympy (crypto lab).

## Session 6 changes
- Cryptography lab types 16–44: Python solves `solves/s16_*.py` … `s44_*.py` and Kali terminal solves `s16_*.sh` … `s44_*.sh`, all verified (44/44 + 44/44). Kali solves use openssl (AES/DES/raw RSA via a rebuilt PEM), hashcat (`-m 1400` hybrid with rules, `-m 10000` Django PBKDF2), ncat coprocesses, `factor`, `bc`, `jq`, `xortool-xor`, `date`, bash `$EPOCHREALTIME`; python3 heredocs or pwntools where no stock CLI exists (continued fractions, Berlekamp-Massey, MT untempering, padding oracle, SHA-256 length extension).
- Not installed/run here, named in guides as the usual tools: RsaCtfTool, randcrack, hash_extender/HashPump, SageMath, PadBuster (installing them from GitHub was not permitted in this environment).
- 29 new type guides (weak key derivation … ECB byte-at-a-time) with worked examples synced from the verified runs; `EXERCISES.md` now C01–C44; crypto `tools/README.md` symptom table covers all 44 types; crypto `scripts/README.md` says which lab solve to adapt for modern attacks; KNOWLEDGE_INDEX lists all 44 and drops crypto from *planned*.
- Lab fixes: `gen_attacks.py` now writes a README for types 28, 30, 34; `solves/common.py` gained `aes_cbc_decrypt()`/`try_key()`; the birthday demo uses a seeded RNG so its documented output is reproducible.

## Session 5 changes
- Every lab-backed worked example (91: web 42, crypto 15, pwn 8, RE 8, forensics 10, osint 2, misc 6) now has a **Kali terminal solution**: `challenges/<category>/scripts/lab/solves/sNN_*.sh` using standard Kali tools (curl, ffuf, sqlmap, whatweb, jq, hashcat, openssl, ncat, tshark, exiftool, foremost/dd, fcrackzip, sqlite3, git, gdb, objdump, ltrace, checksec, ROPgadget, pwntools CLI, xortool, upx, zbarimg, ImageMagick, beef, coreutils). Python one-liners are used only where no stock CLI exists (e.g. base85, z3, pickle payloads) and are commented as such.
- Honest gaps noted in the scripts: zsteg (rubygems blocked here) and binwalk (broken capstone here) are named as the usual Kali commands, but the verified runs use `stego_check.py` and `dd`; repeating-key XOR shows xortool's damaged key and the manual fix.
- `lab_runner.py` (+ web and crypto runners) run the `.sh` solves after the Python ones (`--kali-only` to run just them) and add a "Kali terminal solutions" table to each `RESULTS.md`; `sync_demos.py` copies them into the guides (`demo-kali` markers); `qa_check.py` requires them and checks 100% PASS.
- PWN lab: `06_rop_chain.c` now reads 1024 bytes so ROPgadget's auto-generated `--ropchain` fits.

## Session 4 changes
- New guides: 15 cryptography, 8 pwn, 8 reverse-engineering, 10 digital-forensics, 7 osint, 6 misc (54). Worked examples are copied from verified lab runs by `sync_demos.py`; OSINT live-service types are labelled *illustrative, not executed*.
- New labs (same design as web): `challenges/{pwn,reverse-engineering,digital-forensics,osint,misc}/scripts/lab/` with `build.py` (challenge files generated into git-ignored `public/`), `solves/`, `results/`, `RESULTS.md`, `EXERCISES.md`; misc has local services (61004, 61006).
- New category scripts (18) listed above; each category `scripts/README.md` and the root README have **"which script for which task"** tables and usage tips.
- Shared: `lab_runner.py` + `labkit.py` (common lab runner/helpers); `repo-maintenance/` moved to `shared/scripts/maintenance/`; `run_tests.py` now also tests all category scripts on freshly built lab files; `sync_demos.py` handles every category lab and C sources.
- Root `requirements.txt` for all scripts and labs; README setup updated; KNOWLEDGE_INDEX rebuilt (category table, per-category type tables, remaining planned types).

## Tests (2026-12-12, session 7)
| Check | Result |
|---|---|
| Labs `run_all.py` (Python solves; web · crypto · pwn · RE · forensics · osint · misc) | 42/42 · 44/44 · 21/21 · 21/21 · 21/21 · 9/9 · 14/14 PASS |
| Labs `run_all.py` (Kali terminal solves) | 42/42 · 44/44 · 21/21 · 21/21 · 21/21 · 9/9 · 14/14 PASS |
| `run_tests.py --lab challenges/web/scripts/lab` (all team scripts) | **57/57 PASS** |
| `qa_check.py` | **OK**: 220 Markdown files, 2132 links, 234 Python blocks compile, 181 type guides with all sections in order, worked examples (Python + Kali) in sync |

## Sync status
- **GitHub** `limchamroeurn307-bit/CTF-Team-Knowledge` (**public**: owner decision 2026-12-12, keep it public; was private in session 4), `main`: session 7 content commits `8de60da` … `57c06a5` (see sync log); session 6 content commit `4b04e28`; session 5 content commit `59c23a1`; session 4 content commit `0ba25dd` (verified with `gh api`; all 7 categories show `challenge-types`, `scripts`, `tools`).
- **Google Drive**: *CTF Challenge Archive* (`1OJ09p3E8BdO14ZUg5iqN_-CFsMu00z5WsAJK8DaeE-s`) is current (no archive changes this session). *CTF Master Handbook* (`1W5BoEjtd9Lt6--ZCpgXvmHtqxhWas7lYsWqvLn-NE5E`) keeps its session-1 content. Owner decision (2026-12-12): **no Docs changes needed**; GitHub is the working copy. Don't update or replace the Docs unless the owner asks.

## Sync log
_(only verified operations)_
- 2026-12-12 session 7: GitHub commits `8de60da` (PWN), `998da85` (RE), `fdebdf0` (forensics), `3747d68` (misc), `57c06a5` (OSINT) pushed; each verified with `gh api .../commits/main` right after the push (main = `57c06a5be8704ddb89c775db2af1a97b23c0d20a` at the end). No Drive changes (owner decision).
- 2026-12-12 session 6: GitHub `4b04e28` pushed and verified (`gh api .../commits/main` = `4b04e2837e6a6b8ac1e1277e89c81b7e5f9c6396`; 44 crypto type folders listed). `gh api` reports the repository as **public** (`private: false`); visibility was not changed by this session. Owner confirmed: keep it public (README rule updated: nothing secret or unauthorised in commits).
- 2026-12-12 session 3: GitHub `4524b76`, `545e554` verified with `gh api`; Archive Doc rebuilt in place and renamed; six extra Drive files moved to trash.
- 2026-12-12 session 5: GitHub `59c23a1` pushed and verified (`gh api` main = `59c23a1811dc9f3e011e1ab2007f7078edd5b8da`; 8 `.sh` solves visible in the pwn lab).
- 2026-12-12 session 4: GitHub `0ba25dd` pushed and verified (`gh api .../commits/main` = `0ba25dd967942876e8a5e7f43be3741042b3dccc`; repo private).

## Next action
**Owner's choice. Suggested: record the six team-reported challenges (KNOWLEDGE_INDEX → *Reported but not yet recorded*) from the players' notes, starting with CNCC-2026 IndigoNotes (needs a NoSQL injection / mass assignment web guide); then have each player work through their category's EXERCISES.md.**
