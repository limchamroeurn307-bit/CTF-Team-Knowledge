# PROJECT_STATE

_Last updated: 2026-12-12 (session 5: Kali terminal solutions added to every lab-backed worked example)_

New session: read [README.md](README.md), this file and [KNOWLEDGE_INDEX.md](KNOWLEDGE_INDEX.md) first, then do the **next action** below.

## Status
Every category now has the same layout: `challenge-types/<type>/README.md` guides, `tools/README.md` (first minutes, situation → type, tool notes), `scripts/` (tested scripts, a "Pick the right script" table, and `lab/` with `EXERCISES.md`).

| Category | Type guides | Category scripts (tested) | Lab | Real challenges |
|---|---|---|---|---|
| web | 42 | 7 | 42/42 PASS | 0 |
| cryptography | 15 (classical, encodings, XOR) | 2: `classic_solver.py`, `xor_breaker.py` | 15/15 PASS (44 types planned) | 0 |
| pwn | 8 (ret2win … canary bypass) | 3: `pwn_triage.py`, `find_offset.py`, `exploit_template.py` | 8/8 PASS | 0 |
| reverse-engineering | 8 (strings … dynamic analysis) | 3: `re_triage.py`, `gdb_peek.py`, `pyc_dump.py` | 8/8 PASS | 0 |
| digital-forensics | 10 (signatures … git history) | 3: `stego_check.py`, `carve.py`, `pcap_summary.py` | 10/10 PASS | 0 |
| osint | 7 (2 verified offline, 5 illustrative: need live services) | 3: `exif_gps.py`, `username_variants.py`, `evidence_logger.py` | 2/2 PASS | 0 |
| misc | 6 (encoding chains … python jail) | 4: `qr_decode.py`, `esolang.py`, `zero_width.py`, `nc_solver_template.py` | 6/6 PASS | 0 |
| shared | fundamentals | 5 shared scripts + lab runner, tests, maintenance | — | — |

Six team-reported challenges are listed in KNOWLEDGE_INDEX as *reported but not recorded*; they need the team's notes/files.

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

## Tests (2026-12-12, session 5)
| Check | Result |
|---|---|
| Labs `run_all.py` (Python solves) | 42/42 · 15/15 · 8/8 · 8/8 · 10/10 · 2/2 · 6/6 PASS |
| Labs `run_all.py` (Kali terminal solves) | 42/42 · 15/15 · 8/8 · 8/8 · 10/10 · 2/2 · 6/6 PASS |
| `run_tests.py --lab challenges/web/scripts/lab` (all team scripts) | **57/57 PASS** |
| `qa_check.py` | **OK**: 135 Markdown files, 1175 links, 152 Python blocks compile, 96 type guides with all sections in order, worked examples (Python + Kali) in sync |

## Sync status
- **GitHub** (private) `limchamroeurn307-bit/CTF-Team-Knowledge`, `main`: session 5 content commit `59c23a1`; session 4 content commit `0ba25dd` (verified with `gh api`; all 7 categories show `challenge-types`, `scripts`, `tools`).
- **Google Drive**: *CTF Challenge Archive* (`1OJ09p3E8BdO14ZUg5iqN_-CFsMu00z5WsAJK8DaeE-s`) is current (no archive changes this session). *CTF Master Handbook* (`1W5BoEjtd9Lt6--ZCpgXvmHtqxhWas7lYsWqvLn-NE5E`) still holds session-1 content: the Docs connector can't open it (too large); **waiting for the owner's decision** (replace it with a new short Doc built by `gdoc_requests.py handbook`, or edit by hand).

## Sync log
_(only verified operations)_
- 2026-12-12 session 3: GitHub `4524b76`, `545e554` verified with `gh api`; Archive Doc rebuilt in place and renamed; six extra Drive files moved to trash.
- 2026-12-12 session 5: GitHub `59c23a1` pushed and verified (`gh api` main = `59c23a1811dc9f3e011e1ab2007f7078edd5b8da`; 8 `.sh` solves visible in the pwn lab).
- 2026-12-12 session 4: GitHub `0ba25dd` pushed and verified (`gh api .../commits/main` = `0ba25dd967942876e8a5e7f43be3741042b3dccc`; repo private).

## Next action
**Handbook Doc decision (owner), then cryptography: write lab solves s16–s44 (`challenges/cryptography/scripts/lab/`) and their type guides, same format as the 15 existing ones.**
