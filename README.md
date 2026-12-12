# CTF-Team-Knowledge

Practical, searchable knowledge base for our four-person CTF team. It holds two things: **preparation knowledge** (type guides, tools, tested scripts) and **real challenge records** (every challenge we attempt, solved or not). Organised as category → challenge type → individual challenge. Learn once, document clearly, reuse often.

| Player | Specialty | Everyone |
|---|---|---|
| P1 | Reverse Engineering + Digital Forensics | OSINT, Linux, Python, networking, file identification, encoding, Git, writeups |
| P2 | Cryptography | |
| P3 | PWN / Binary Exploitation | |
| P4 | Web Exploitation | |

## Navigation
- **[PROJECT_STATE.md](PROJECT_STATE.md):** progress, sync status, next action. *Read first in every session.*
- **[KNOWLEDGE_INDEX.md](KNOWLEDGE_INDEX.md):** every type guide and every archived challenge.
- **[CHALLENGE_TEMPLATE.md](CHALLENGE_TEMPLATE.md):** format for each challenge record.
- **`challenges/<category>/`**, one per category (`osint`, `digital-forensics`, `web`, `cryptography`, `reverse-engineering`, `pwn`, `misc`):
  - `challenge-types/<type>/README.md`: guide for that type; `challenge-types/<type>/<challenge-name-event-year>/writeup.md`: a real challenge
  - `tools/README.md`: category tool notes and triage tables
  - `scripts/`: tested category scripts and the local practice lab (`scripts/lab/`, with `EXERCISES.md`)
- **[challenges/shared/](challenges/shared/README.md):** universal workflow, competition and training routine, AI rules; [shared scripts](challenges/shared/scripts/README.md) used by several categories, the lab runner, tests and repository maintenance tools.

Folders are created when their first guide or challenge is added.

## Setup
```bash
git clone https://github.com/limchamroeurn307-bit/CTF-Team-Knowledge && cd CTF-Team-Knowledge
pip install -r requirements.txt                       # Python packages for all scripts and labs
sudo apt install gcc gdb binutils upx-ucl tshark libimage-exiftool-perl foremost zip unzip libzbar0 zbar-tools sqlite3 xxd git \
     ltrace checksec ncat jq ffuf sqlmap hashcat fcrackzip imagemagick beef \
     golang rustc default-jdk nodejs crc32                                            # Kali already ships most of these
pip install xortool ROPgadget                          # if not already on Kali
pip install angr                                       # only for RE type 15 (large; best in a separate venv)
python3 challenges/shared/scripts/tests/run_tests.py --lab challenges/web/scripts/lab   # test every team script
python3 challenges/<category>/scripts/lab/run_all.py            # verify a category lab (all must PASS)
python3 challenges/<category>/scripts/lab/run_all.py --serve    # practise: build the challenge files / start services
python3 challenges/shared/scripts/maintenance/qa_check.py       # before every commit
```

## Which script for which task
Every category's `scripts/README.md` starts with a **"Pick the right script"** table (task → script → command). The short version:

| Situation | First script | Then |
|---|---|---|
| Any unknown file | `challenges/shared/scripts/file_triage.py FILE` | the category it points to |
| "Is the flag just hidden in here?" | `challenges/shared/scripts/flag_search.py FILE_OR_DIR -r` | — |
| Text that looks encoded | `challenges/shared/scripts/encoding_detector.py TEXT_OR_FILE` | misc [encoding chains](challenges/misc/challenge-types/encoding-chains/README.md) |
| Hash | `challenges/shared/scripts/hash_identifier.py HASH -w WORDLIST` | hashcat/john |
| Web target | `challenges/web/scripts/http_inspector.py URL` | `directory_enum_helper.py`, `response_analyzer.py` |
| Ciphertext (letters) / XOR | `challenges/cryptography/scripts/classic_solver.py analyze FILE` / `xor_breaker.py` | the type guide it names |
| Binary to exploit | `challenges/pwn/scripts/pwn_triage.py ./chall` | `find_offset.py` → `exploit_template.py` |
| Binary/pyc to understand | `challenges/reverse-engineering/scripts/re_triage.py FILE` | `gdb_peek.py` / `pyc_dump.py` |
| Image / pcap / blob with files inside | `challenges/digital-forensics/scripts/stego_check.py` / `pcap_summary.py` / `carve.py` | the type guide |
| Photo location / handle / evidence log | `challenges/osint/scripts/exif_gps.py` / `username_variants.py` / `evidence_logger.py` | map + manual verification |
| QR, esolang, invisible text, `nc` quiz | `challenges/misc/scripts/qr_decode.py` / `esolang.py` / `zero_width.py` / `nc_solver_template.py` | — |

**Tips for using scripts well**
1. **Triage first, then specialise:** run the category's triage script (`*_triage.py`, `stego_check.py`, `pcap_summary.py`) before anything else: it prints which type guide to open.
2. **Read `--help` once:** every script documents its options, limits and what it never does (most never run the challenge file or touch the network).
3. **Scripts give leads, not answers:** confirm each finding by hand (open the file, rerun the command) and record the exact command and output in the writeup.
4. **Know when to stop:** if a script says "nothing found", switch method (the guide's *If that fails* list) instead of re-running it with random options.
5. **Only run challenge binaries in a VM** (`gdb_peek.py`, `find_offset.py --cyclic` and the RE/PWN labs execute programs).
6. **Practise on the labs:** each `scripts/lab/EXERCISES.md` is solvable with that category's scripts; it's the fastest way to learn which script fits which task.

**Kali terminal solutions:** every lab-backed worked example also shows the same solve as a Kali terminal session (`scripts/lab/solves/sNN_*.sh`: curl, sqlmap, ffuf, tshark, exiftool, gdb, ltrace, ROPgadget, hashcat, xortool, coreutils…). They are run and checked by `run_all.py` like the Python solves.

## New challenge: checklist
1. Classify the category and exact type; search KNOWLEDGE_INDEX and `challenges/` for an existing record.
2. Create `challenges/<category>/challenge-types/<type>/<challenge-name-event-year>/writeup.md` from the template (plus `solve.py` / authorised `files/` only if needed).
3. Feed reusable lessons into the type `README.md`; add the row to KNOWLEDGE_INDEX; commit.

## Rules
- "Verified" means executed (see each lab's `RESULTS.md`); untested material is labelled. Never invent flags, outputs or steps.
- No passwords, tokens, private keys, personal data, real flags or unauthorised challenge files in commits. **The repository is public:** anything committed can be read by anyone.
- Only analyse or exploit local labs and authorised CTF targets. Never execute unknown files outside a VM.
- Google Drive folder *CTF Team Preparation* is the reading layer: **CTF Preparation Handbook** and **CTF Challenge Archive**, which link back here for details. GitHub is the source of truth.
